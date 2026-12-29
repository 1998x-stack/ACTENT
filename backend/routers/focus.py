"""Single-session execution and measured effort."""
from datetime import datetime, timezone
from statistics import median
from typing import Literal
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from database.sqlite import get_db
from routers.auth import get_current_user
from routers.planning import Strict, Name, key_header, transact

router = APIRouter(prefix='/api/v1',tags=['focus'])


class Start(Strict):
    task_id: Name


class Transition(Strict):
    status: Literal['active','paused','completed','cancelled']
    note: str = Field('',max_length=2000)


def clock():
    return datetime.now(timezone.utc)


def session(row, now):
    result = dict(row)
    end = row['ended_at'] or row['paused_at']
    end = datetime.fromisoformat(end) if end else now
    duration = (end-datetime.fromisoformat(row['started_at'])).total_seconds()-row['paused_seconds']
    result['elapsed_seconds'] = int(max(0,duration))
    return result


def current(db,owner):
    return db.execute('SELECT * FROM focus_sessions WHERE owner_id=? AND ended_at IS NULL',(owner,)).fetchone()


@router.get('/focus/sessions/current')
def get_session(user=Depends(get_current_user),db=Depends(get_db)):
    row = current(db,user.id)
    return session(row,clock()) if row else None


@router.post('/focus/sessions')
def start(body:Start,key:str=key_header,user=Depends(get_current_user),db=Depends(get_db)):
    def write():
        task = db.execute('SELECT * FROM tasks WHERE user_id=? AND id=?',(user.id,body.task_id)).fetchone()
        if not task:
            raise HTTPException(404,'找不到任务')
        if current(db,user.id):
            raise HTTPException(409,'请先结束当前专注')
        if task['completed'] or db.execute("""SELECT 1 FROM dependencies d JOIN tasks p ON p.id=d.prerequisite_id
            WHERE d.owner_id=? AND d.task_id=? AND p.completed=0""",(user.id,body.task_id)).fetchone():
            raise HTTPException(409,'任务已完成或仍有前置行动')
        now = clock()
        db.execute("""INSERT INTO focus_sessions(id,owner_id,task_id,started_at,status)
                      VALUES(?,?,?,?,'active')""",(uuid.uuid4().hex,user.id,body.task_id,now.isoformat()))
        return session(current(db,user.id),now)
    return transact(db,user.id,'focus',key,body,write)


@router.post('/focus/sessions/{sid}/transition')
def transition(sid:str,body:Transition,key:str=key_header,user=Depends(get_current_user),db=Depends(get_db)):
    def write():
        row = db.execute("SELECT * FROM focus_sessions WHERE id=? AND owner_id=?",(sid,user.id)).fetchone()
        if not row:
            raise HTTPException(404,'找不到专注记录')
        if row['ended_at'] or row['status']==body.status:
            raise HTTPException(409,'专注状态已变化')
        now = clock()
        paused = row['paused_seconds']
        if row['paused_at']:
            paused += max(0,(now-datetime.fromisoformat(row['paused_at'])).total_seconds())
        ended = now.isoformat() if body.status in ('completed','cancelled') else None
        since = now.isoformat() if body.status=='paused' else None
        db.execute("""UPDATE focus_sessions SET status=?,paused_seconds=?,paused_at=?,ended_at=?,note=?
                      WHERE id=? AND owner_id=?""",(body.status,paused,since,ended,body.note,sid,user.id))
        if body.status=='completed':
            db.execute("UPDATE tasks SET completed=1,completed_at=?,updated_at=? WHERE user_id=? AND id=?",
                       (ended,ended,user.id,row['task_id']))
        return session(db.execute('SELECT * FROM focus_sessions WHERE id=? AND owner_id=?',(sid,user.id)).fetchone(),now)
    return transact(db,user.id,'transition/'+sid,key,body,write)


@router.get('/reflection/summary')
def summary(user=Depends(get_current_user),db=Depends(get_db)):
    rows = db.execute("""SELECT s.*,t.category,t.completed,a.estimated_minutes FROM focus_sessions s
             LEFT JOIN tasks t ON t.id=s.task_id AND t.user_id=s.owner_id
             LEFT JOIN action_details a ON a.task_id=t.id AND a.owner_id=s.owner_id
             WHERE s.owner_id=? AND s.status='completed'""",(user.id,))
    total = 0
    effort = {}
    for row in rows:
        seconds = session(row,clock())['elapsed_seconds']
        total += seconds
        if row['completed'] and seconds and row['estimated_minutes']:
            key = (row['task_id'],row['category'],row['estimated_minutes'])
            effort[key] = effort.get(key,0)+seconds
    samples = {}
    for (_,category,estimate),seconds in effort.items():
        samples.setdefault(category,[]).append(seconds/(60*estimate))
    return {'seconds':total,'calibration':{k:{'count':len(v),'factor':max(.5,min(3,median(v)))}
            for k,v in samples.items() if len(v)>=5}}


@router.delete('/me/focus-history')
def clear_history(confirm:bool,user=Depends(get_current_user),db=Depends(get_db)):
    if not confirm:
        raise HTTPException(422,'需要确认')
    db.execute('BEGIN IMMEDIATE')
    # Keep retry keys as tombstones without retaining session notes in receipts.
    db.execute("""UPDATE receipts SET response='{}',digest='' WHERE owner_id=? AND
                  (route='focus' OR route LIKE 'transition/%') AND
                  json_extract(response,'$.id') IN
                  (SELECT id FROM focus_sessions WHERE owner_id=? AND ended_at IS NOT NULL)""",(user.id,user.id))
    deleted=db.execute("DELETE FROM focus_sessions WHERE owner_id=? AND ended_at IS NOT NULL",(user.id,)).rowcount
    db.commit()
    return {'deleted':deleted}
