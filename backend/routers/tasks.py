"""Task management router."""
import uuid
import time
import json
import hashlib
from fastapi import Header
from typing import Literal
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator, AliasChoices
from loguru import logger

from routers.auth import get_current_user, oauth2_scheme
from database.sqlite import get_db
from audit.jsonl_writer import log_api_request

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

# Urgency time-decay mapping: (max_seconds, urgency_level)
URGENCY_DECAY = [
    (365*24*3600, 0), (183*24*3600, 1), (91*24*3600, 2),
    (30*24*3600, 3), (7*24*3600, 4), (3*24*3600, 5),
    (24*3600, 6), (10*3600, 7), (4*3600, 8),
    (2*3600, 9), (3600, 10), (1800, 11), (0, 12),
]

def calc_urgency(deadline_str, now=None):
    if not deadline_str: return None
    try:
        deadline = datetime.fromisoformat(deadline_str)
    except ValueError:
        return None
    if deadline.tzinfo is None:
        return None
    remaining = (deadline - (now or datetime.now(timezone.utc))).total_seconds()
    for max_sec, urg in URGENCY_DECAY:
        if remaining > max_sec: return urg
    return 12


class SubtaskCreate(BaseModel):
    id: str | None = None
    text: str = Field(min_length=1)
    done: bool = False
    sort_order: int = Field(0, validation_alias=AliasChoices("sort_order","order"))

class Input(BaseModel):
    @field_validator("deadline", "reminder_at", check_fields=False)
    @classmethod
    def instant(cls, value):
        if value is not None and datetime.fromisoformat(value).tzinfo is None:
            raise ValueError("请指定时区")
        return value

    @field_validator("title", check_fields=False)
    @classmethod
    def title_required(cls, value):
        if not value or not value.strip():
            raise ValueError("请输入标题")
        return value


class ActionFields(Input):
    urgency_mode: Literal['manual','auto'] | None = None
    estimated_minutes: int | None = Field(None,gt=0,le=10000000)
    remaining_minutes: int | None = Field(None,ge=0,le=10000000)
    long_term_value: float | None = Field(None,ge=0,le=1)
    next_action: str = Field("",max_length=2000)
    acceptance_criteria: str = Field("",max_length=2000)
    cue: str | None = Field(None,max_length=2000)
    response: str | None = Field(None,max_length=2000)
    obstacle: str | None = Field(None,max_length=2000)
    coping_plan: str | None = Field(None,max_length=2000)
    alternative: str | None = Field(None,max_length=2000)


def save_details(db, owner, task_id, fields):
    db.execute("INSERT OR IGNORE INTO action_details(task_id,owner_id) VALUES(?,?)",(task_id,owner))
    keys = [k for k in ActionFields.model_fields if k in fields and k != 'urgency_mode']
    if keys:
        clause = ", ".join(k+"=?" for k in keys)
        db.execute(f"UPDATE action_details SET {clause} WHERE task_id=? AND owner_id=?",
                   [fields[k] for k in keys]+[task_id,owner])


def resolve_urgency(db, owner, row, fields):
    previous = db.execute("SELECT * FROM action_details WHERE task_id=? AND owner_id=?",
                          (row['id'],owner)).fetchone()
    manual = previous['manual_urgency']
    if manual is None:
        manual = row['urgency']
    mode = fields.get('urgency_mode') or previous['urgency_mode'] or ('auto' if row['deadline'] else 'manual')
    if 'urgency' in fields and (mode == 'manual' or previous['manual_urgency'] is None):
        manual = fields['urgency']
    computed = calc_urgency(fields.get('deadline',row['deadline']))
    db.execute("""UPDATE action_details SET manual_urgency=?,computed_urgency=?,urgency_mode=?
                  WHERE owner_id=? AND task_id=?""",(manual,computed,mode,owner,row['id']))
    return computed if mode=='auto' and computed is not None else manual


class TaskCreate(ActionFields):
    title: str
    description: str = ""
    category: str = "other"
    importance: int = Field(5, ge=1, le=7)
    urgency: int = Field(8, ge=0, le=12)
    deadline: str | None = None
    notes: str = ""
    reminder_at: str | None = None
    subtasks: list[SubtaskCreate] = []

class TaskUpdate(ActionFields):
    version: int | None = Field(None,ge=1)
    completed: bool | None = None
    subtasks: list[SubtaskCreate] | None = None

    @model_validator(mode="after")
    def nullable(self):
        if any(getattr(self, k) is None for k in self.model_fields_set - {"deadline","reminder_at"} - set(ActionFields.model_fields)):
            raise ValueError("字段不能为空")
        return self

    title: str | None = None
    description: str | None = None
    category: str | None = None
    importance: int | None = Field(None, ge=1, le=7)
    urgency: int | None = Field(None, ge=0, le=12)
    deadline: str | None = None
    notes: str | None = None
    reminder_at: str | None = None

class SubtaskResponse(BaseModel):
    id: str
    text: str
    done: bool
    sort_order: int

class TaskResponse(BaseModel):
    details: dict | None = None
    id: str
    user_id: str
    title: str
    description: str
    category: str
    importance: int
    urgency: int
    deadline: str | None
    created_at: str
    updated_at: str
    completed: bool
    completed_at: str | None
    notes: str
    reminder_at: str | None
    polish_data: dict | None = None
    subtasks: list[SubtaskResponse] = []


def _row_to_task(row) -> dict:
    return {
        "id": row["id"], "user_id": row["user_id"], "title": row["title"],
        "description": row["description"], "category": row["category"],
        "importance": row["importance"], "urgency": row["urgency"],
        "deadline": row["deadline"], "created_at": row["created_at"],
        "updated_at": row["updated_at"], "completed": bool(row["completed"]),
        "completed_at": row["completed_at"], "notes": row["notes"],
        "reminder_at": row["reminder_at"], "polish_data": None, "subtasks": [],
    }

def _load_subtasks(db, task_id):
    rows = db.execute("SELECT * FROM subtasks WHERE task_id = ? ORDER BY sort_order", (task_id,)).fetchall()
    return [{"id": r["id"], "text": r["text"], "done": bool(r["done"]), "sort_order": r["sort_order"]} for r in rows]


@router.get("", response_model=list[TaskResponse])
def list_tasks(category: str | None = None, completed: bool | None = None,
               user=Depends(get_current_user), db=Depends(get_db)):
    query = "SELECT * FROM tasks WHERE user_id = ?"
    params = [user.id]
    if category:
        query += " AND category = ?"
        params.append(category)
    if completed is not None:
        query += " AND completed = ?"
        params.append(1 if completed else 0)
    query += " ORDER BY created_at DESC"
    rows = db.execute(query, params).fetchall()
    return hydrate(db,rows,user.id)


def hydrate(db,rows,owner):
    tasks = [_row_to_task(r) for r in rows]
    by_id = {t["id"]: t for t in tasks}
    for start in range(0,len(rows),500):
        ids = [row["id"] for row in rows[start:start+500]]
        placeholders = ','.join('?' for _ in ids)
        for detail in db.execute(f"SELECT a.*,i.title AS goal_title FROM action_details a LEFT JOIN intentions i ON i.id=a.intention_id AND i.owner_id=a.owner_id WHERE a.owner_id=? AND a.task_id IN ({placeholders})",[owner,*ids]):
            by_id[detail["task_id"]]["details"] = dict(detail)
        for sub in db.execute(f"SELECT * FROM subtasks WHERE task_id IN ({placeholders}) ORDER BY sort_order",ids):
            by_id[sub["task_id"]]["subtasks"].append(dict(sub))
    return tasks


@router.post("", response_model=TaskResponse, status_code=201)
def create_legacy(body: TaskCreate, key: str | None = Header(None, alias="Idempotency-Key", max_length=128), user=Depends(get_current_user), db=Depends(get_db)):
    return create_task(body,key,user,db,route="tasks")


def create_task(body,key,user,db,route):
    t0 = time.time()
    db.execute("BEGIN IMMEDIATE")
    if key:
        digest = hashlib.sha256(json.dumps(body.model_dump(),sort_keys=True).encode()).hexdigest()
        previous = db.execute("SELECT * FROM receipts WHERE owner_id=? AND route=? AND key=?", (user.id,route,key)).fetchone()
        if previous:
            if previous["digest"] != digest:
                raise HTTPException(409,"请求内容已变更")
            return json.loads(previous["response"])
    task_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc).isoformat()
    db.execute(
        """INSERT INTO tasks (id, user_id, title, description, category, importance, urgency, deadline, created_at, updated_at, notes, reminder_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (task_id, user.id, body.title, body.description, body.category,
         body.importance, body.urgency, body.deadline, now, now, body.notes, body.reminder_at))
    for st in body.subtasks:
        db.execute("INSERT INTO subtasks (id, task_id, text, done, sort_order) VALUES (?, ?, ?, ?, ?)",
                   (uuid.uuid4().hex, task_id, st.text, 1 if st.done else 0, st.sort_order))
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    save_details(db,user.id,task_id,body.model_dump())
    urgency = resolve_urgency(db,user.id,row,body.model_dump())
    if urgency != row["urgency"]:
        db.execute("UPDATE tasks SET urgency=? WHERE id=?",(urgency,task_id))
    task = _row_to_task(row)
    task["urgency"] = urgency
    task["details"] = dict(db.execute("SELECT * FROM action_details WHERE task_id=?",(task_id,)).fetchone())
    task["subtasks"] = _load_subtasks(db, task_id)
    if key:
        db.execute("INSERT INTO receipts VALUES (?,?,?,?,?)", (user.id,route,key,digest,json.dumps(task)))
    db.commit()
    log_api_request("POST", "/api/tasks", user.id, 201, (time.time() - t0) * 1000)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    row = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user.id)).fetchone()
    if not row: raise HTTPException(404, "Task not found")
    t = _row_to_task(row)
    detail = db.execute("SELECT a.*,i.title AS goal_title FROM action_details a LEFT JOIN intentions i ON i.id=a.intention_id AND i.owner_id=a.owner_id WHERE a.task_id=? AND a.owner_id=?",(task_id,user.id)).fetchone()
    t["details"] = dict(detail) if detail else None
    t["subtasks"] = _load_subtasks(db, task_id)
    return t


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: str, body: TaskUpdate, user=Depends(get_current_user), db=Depends(get_db)):
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user.id)).fetchone()
    if not row: raise HTTPException(404, "Task not found")
    if body.completed:
        ensure_idle(db,user.id,task_id)
    fields = body.model_dump(exclude_unset=True)
    save_details(db,user.id,task_id,fields)
    if body.version is not None:
        version = db.execute("SELECT version FROM action_details WHERE task_id=?", (task_id,)).fetchone()[0]
        if version != body.version:
            raise HTTPException(409,"任务已更改，请刷新后重试")
    updates = body.model_dump(exclude_unset=True, exclude={"subtasks","version"} | set(ActionFields.model_fields))
    if fields.keys() & {"deadline","urgency","urgency_mode"}:
        updates["urgency"] = resolve_urgency(db,user.id,row,fields)
    if fields.keys() & ActionFields.model_fields.keys():
        updates["updated_at"] = None
    if body.completed is not None and body.completed != bool(row["completed"]):
        updates["completed_at"] = datetime.now(timezone.utc).isoformat() if body.completed else None
    if body.subtasks is not None:
        existing = {st["id"] for st in _load_subtasks(db,task_id)}
        db.execute("DELETE FROM subtasks WHERE task_id=?", (task_id,))
        for st in body.subtasks:
            sid = st.id if st.id in existing else uuid.uuid4().hex
            existing.discard(sid)
            db.execute("INSERT INTO subtasks VALUES (?,?,?,?,?)",(sid,task_id,st.text,st.done,st.sort_order))
        updates["updated_at"] = None
    if updates:
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        db.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", list(updates.values()) + [task_id])
        db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    t = _row_to_task(row)
    detail = db.execute("SELECT a.*,i.title AS goal_title FROM action_details a LEFT JOIN intentions i ON i.id=a.intention_id AND i.owner_id=a.owner_id WHERE a.task_id=? AND a.owner_id=?",(task_id,user.id)).fetchone()
    t["details"] = dict(detail) if detail else None
    t["subtasks"] = _load_subtasks(db, task_id)
    return t


def ensure_idle(db,owner,tid):
    if db.execute("SELECT 1 FROM focus_sessions WHERE owner_id=? AND task_id=? AND ended_at IS NULL",
                  (owner,tid)).fetchone():
        raise HTTPException(409,"请先结束此任务的专注")


@router.delete("/{task_id}")
def delete_task(task_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("SELECT id,completed_at FROM tasks WHERE id = ? AND user_id = ?", (task_id, user.id)).fetchone()
    if not row: raise HTTPException(404, "Task not found")
    ensure_idle(db,user.id,task_id)
    if db.execute("SELECT 1 FROM dependencies WHERE owner_id=? AND prerequisite_id=?", (user.id,task_id)).fetchone():
        raise HTTPException(409,"此任务是其他行动的前置条件，请先解除依赖")
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id=?", (task_id,user.id))
    db.commit()
    return {"ok": True}


@router.post("/{task_id}/complete")
def complete_task(task_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("SELECT id,completed_at FROM tasks WHERE id = ? AND user_id = ?", (task_id, user.id)).fetchone()
    if not row: raise HTTPException(404, "Task not found")
    ensure_idle(db,user.id,task_id)
    if row["completed_at"]:
        return {"ok":True,"completed_at":row["completed_at"]}
    now = datetime.now(timezone.utc).isoformat()
    db.execute("UPDATE tasks SET completed = 1, completed_at = ?, updated_at = ? WHERE id = ?", (now, now, task_id))
    db.commit()
    return {"ok": True, "completed_at": now}


@router.post("/refresh", response_model=list[TaskResponse])
def refresh_tasks(user=Depends(get_current_user), db=Depends(get_db)):
    db.execute("BEGIN IMMEDIATE")
    rows = db.execute("SELECT * FROM tasks WHERE user_id = ? AND completed = 0", (user.id,)).fetchall()
    now_iso = datetime.now(timezone.utc).isoformat()
    for row in rows:
        if row["deadline"]:
            save_details(db,user.id,row["id"],{})
            new_urg = resolve_urgency(db,user.id,row,{})
            if new_urg is not None and new_urg != row["urgency"]:
                db.execute("UPDATE tasks SET urgency = ?, updated_at = ? WHERE id = ?", (new_urg, now_iso, row["id"]))
    db.commit()
    return list_tasks(completed=False, user=user, db=db)


class LegacyTask(BaseModel):
    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = ""
    category: str = "other"
    importance: int = Field(4,ge=1,le=7)
    urgency: int = Field(6,ge=0,le=12)
    deadline: str | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    completed: bool = False
    completedAt: str | None = None
    notes: str = ""
    reminderAt: str | None = None
    subtasks: list[SubtaskCreate] = []
    model_config = {"extra":"allow"}


@router.post("/migrate")
def migrate_tasks(body: list[LegacyTask], workspace: str, user=Depends(get_current_user), db=Depends(get_db)):
    if not workspace.strip() or len({t.id for t in body}) != len(body):
        raise HTTPException(422,"工作区为空或存在重复编号")
    db.execute("BEGIN IMMEDIATE")
    migrated = 0
    ambiguous = []
    for t in body:
        task_id = uuid.uuid4().hex
        source = (user.id,workspace,t.id)
        if db.execute("SELECT 1 FROM legacy_sources WHERE owner_id=? AND workspace=? AND original_id=?",source).fetchone():
            continue
        db.execute("INSERT INTO legacy_sources VALUES(?,?,?,?,?)",(*source,task_id,t.model_dump_json()))
        if any(v and calc_urgency(v) is None for v in (t.deadline,t.reminderAt)):
            ambiguous.append(t.id)
        now = datetime.now(timezone.utc).isoformat()
        db.execute("""INSERT INTO tasks(id,user_id,title,description,category,importance,urgency,deadline,
                    created_at,updated_at,completed,completed_at,notes,reminder_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (task_id,user.id,t.title,t.description,t.category,t.importance,t.urgency,t.deadline,
                    t.createdAt or now,t.updatedAt or now,t.completed,t.completedAt,t.notes,t.reminderAt))
        for st in t.subtasks:
            db.execute("INSERT INTO subtasks VALUES (?,?,?,?,?)",(uuid.uuid4().hex,task_id,st.text,st.done,st.sort_order))
        migrated += 1
    db.commit()
    return {"migrated":migrated,"failed":0,"ambiguous":ambiguous}
