from __future__ import annotations

import json
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models import ActionLog,Dependent,WorkflowRun
def _j(v): return json.dumps(v, ensure_ascii=False, default=str)
def log_action(db:Session,workflow_id:str,agent_name:str,action_type:str,action_input:dict,action_output:dict,status:str='success'):
    db.add(ActionLog(workflow_id=workflow_id,agent_name=agent_name,action_type=action_type,action_input=_j(action_input),action_output=_j(action_output),status=status))
    db.commit()
def create_workflow_run(db:Session,workflow_id:str,user_id:int,prompt:str,dependent_name:str|None):
    row=WorkflowRun(workflow_id=workflow_id,user_id=user_id,prompt=prompt,dependent_name=dependent_name,status='running')
    db.add(row); db.commit(); return row
def finish_workflow_run(db:Session,workflow_id:str,summary:str,status:str='completed'):
    row=db.query(WorkflowRun).filter(WorkflowRun.workflow_id==workflow_id).first()
    if row:
        row.summary=summary; row.status=status; db.commit()
    return row
def find_dependent_by_name(db:Session,user_id:int,name:str):
    return db.query(Dependent).filter(Dependent.user_id==user_id, Dependent.name.ilike(name)).first()
def list_workflow_history(db:Session,user_id:int,limit:int=20):
    return db.query(WorkflowRun).filter(WorkflowRun.user_id==user_id).order_by(desc(WorkflowRun.created_at)).limit(limit).all()
