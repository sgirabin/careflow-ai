from __future__ import annotations

from typing import Optional
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import APP_NAME,APP_VERSION
from app.db import Base,engine,get_db
from app.models import ActionLog
from app.schemas import McpToolCallRequest,SeedResponse,WorkflowPlanRequest,WorkflowPlanResponse,WorkflowRequest,WorkflowResponse
from app.agents.coordinator import CoordinatorAgent
from app.mcp.registry import call_tool,list_audit_actions,list_tools,plan_tool_calls
from app.services.parser import parse_prompt
from app.services.seed import seed_demo_data
from app.tools.db_tool import list_workflow_history
Base.metadata.create_all(bind=engine)
app=FastAPI(title=APP_NAME,version=APP_VERSION,description='Hackathon-ready multi-agent caregiver workflow service with demo UI, REST API, and persistent action history.')
templates=Jinja2Templates(directory='app/templates')
@app.get('/health')
def health(db:Session=Depends(get_db)):
    return {'status':'ok','app':APP_NAME,'version':APP_VERSION,'logs':db.query(ActionLog).count()}
@app.get('/',response_class=HTMLResponse)
def home(request:Request):
    return templates.TemplateResponse('index.html',{'request':request,'app_name':APP_NAME})
@app.post('/seed-demo',response_model=SeedResponse)
def seed(db:Session=Depends(get_db)):
    return seed_demo_data(db)
@app.get('/api/v1/mcp/tools')
def mcp_tools():
    return {'count':len(list_tools()),'tools':list_tools()}
@app.post('/api/v1/mcp/tools/call')
def mcp_call(payload:McpToolCallRequest,db:Session=Depends(get_db)):
    try:
        return {'tool':payload.tool_name,'status':'success','result':call_tool(db,payload.tool_name,payload.arguments)}
    except Exception as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
@app.get('/api/v1/audit')
def audit(workflow_id:Optional[str]=None,limit:int=50,db:Session=Depends(get_db)):
    return list_audit_actions(db,workflow_id,limit)
@app.post('/api/v1/workflows/plan',response_model=WorkflowPlanResponse)
def plan_workflow(payload:WorkflowPlanRequest):
    parsed_plan=parse_prompt(payload.prompt)
    return {'user_id':payload.user_id,'prompt':payload.prompt,'parsed_plan':parsed_plan,'planned_tool_calls':plan_tool_calls(payload.user_id,parsed_plan),'approval_required':True}
@app.post('/api/v1/workflows/run',response_model=WorkflowResponse)
def run_workflow(payload:WorkflowRequest,db:Session=Depends(get_db)):
    try:
        parsed_plan=parse_prompt(payload.prompt)
        return CoordinatorAgent().run(db=db,user_id=payload.user_id,prompt=payload.prompt,parsed_plan=parsed_plan)
    except Exception as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
@app.get('/api/v1/history/{user_id}')
def history(user_id:int,db:Session=Depends(get_db)):
    rows=list_workflow_history(db,user_id)
    return {'user_id':user_id,'count':len(rows),'items':[{'workflow_id':r.workflow_id,'summary':r.summary,'prompt':r.prompt,'dependent_name':r.dependent_name,'status':r.status,'created_at':r.created_at.isoformat() if r.created_at else None} for r in rows]}
