from __future__ import annotations

from sqlalchemy.orm import Session
from app.models import Task
def create_task(db:Session,dependent_id:int|None,title:str,due_time:str|None=None):
    t=Task(dependent_id=dependent_id,title=title,due_time=due_time,status='open',external_ref=f'task-{title[:12].replace(" ","-").lower()}')
    db.add(t); db.commit(); db.refresh(t)
    return {'task_id':t.id,'title':t.title,'due_time':t.due_time,'status':t.status,'external_ref':t.external_ref}
