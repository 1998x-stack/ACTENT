"""Versioned task collection backed by the same rows as the legacy API."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
import jwt
from pydantic import BaseModel, Field

from config import settings
from routers import tasks
from routers.auth import get_current_user
from database.sqlite import get_db
from routers.planning import key_header

router = APIRouter(prefix='/api/v1',tags=['tasks'])


@router.post('/tasks',status_code=201,response_model=tasks.TaskResponse)
def create(body:tasks.TaskCreate,key:str=key_header,user=Depends(get_current_user),db=Depends(get_db)):
    return tasks.create_task(body,key,user,db,route='v1/tasks')


@router.get('/tasks')
def page(limit:int=Query(50,ge=1,le=200),cursor:str|None=None,category:str|None=None,
         completed:bool|None=None,user=Depends(get_current_user),db=Depends(get_db)):
    binding = dict(sub=user.id,category=category,completed=completed,sort='created_at,id DESC')
    where,params = ['user_id=?'],[user.id]
    if cursor is not None:
        try:
            data = jwt.decode(cursor,settings.jwt_secret,algorithms=['HS256'],audience='task-page',
                              options={'require':['exp','sub','last','id']})
            if any(data.get(k)!=v for k,v in binding.items()):
                raise jwt.InvalidTokenError()
        except jwt.InvalidTokenError:
            raise HTTPException(422,'分页凭据无效')
        where.append('(created_at,id)<(?,?)')
        params.extend([data['last'],data['id']])
    for field,value in [('category',category),('completed',completed)]:
        if value is not None:
            where.append(field+'=?')
            params.append(value)
    rows=db.execute('SELECT * FROM tasks WHERE '+' AND '.join(where)+' ORDER BY created_at DESC,id DESC LIMIT ?',
                    params+[limit+1]).fetchall()
    following=None
    if len(rows)>limit:
        last=rows[limit-1]
        following=jwt.encode(dict(binding,aud='task-page',last=last['created_at'],id=last['id'],
                             exp=datetime.now(timezone.utc)+timedelta(hours=1)),settings.jwt_secret,algorithm='HS256')
    return {'items':tasks.hydrate(db,rows[:limit],user.id),'next_cursor':following}


router.add_api_route('/tasks/{task_id}',tasks.get_task,methods=['GET'],response_model=tasks.TaskResponse)
router.add_api_route('/tasks/{task_id}',tasks.delete_task,methods=['DELETE'])


class ActionPlan(BaseModel):
    model_config = {"extra":"forbid", "str_strip_whitespace":True}
    obstacle: str | None = Field(None,max_length=2000)
    coping_plan: str | None = Field(None,max_length=2000)
    alternative: str | None = Field(None,max_length=2000)
    version: int = Field(ge=1)
    cue: str = Field(min_length=1,max_length=2000)
    response: str = Field(min_length=1,max_length=2000)


PLAN_KEYS = ('cue','response','obstacle','coping_plan','alternative')


@router.get('/tasks/{task_id}/action-plan')
def read_plan(task_id:str,user=Depends(get_current_user),db=Depends(get_db)):
    detail=tasks.get_task(task_id,user,db)['details']
    if not detail or not any(detail[k] for k in PLAN_KEYS):
        raise HTTPException(404,'未设置行动线索')
    return {k:detail[k] for k in (*PLAN_KEYS,'version')}


@router.put('/tasks/{task_id}/action-plan')
def put_plan(task_id:str,body:ActionPlan,user=Depends(get_current_user),db=Depends(get_db)):
    fields={k:getattr(body,k) for k in PLAN_KEYS}
    updated = tasks.update_task(task_id,tasks.TaskUpdate(version=body.version,**fields),user,db)
    return {k:updated['details'][k] for k in (*PLAN_KEYS,'version')}


@router.delete('/tasks/{task_id}/action-plan')
def clear_plan(task_id:str,version:int=Query(ge=1),user=Depends(get_current_user),db=Depends(get_db)):
    tasks.update_task(task_id,tasks.TaskUpdate(version=version,**dict.fromkeys(PLAN_KEYS)),user,db)
    return {'ok':True}
