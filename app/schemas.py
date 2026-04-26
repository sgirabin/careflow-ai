from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
class WorkflowRequest(BaseModel):
    user_id:int=Field(...,description='Use 1 after seeding demo data')
    prompt:str
class WorkflowStep(BaseModel):
    agent:str
    action:str
    result:Dict[str,Any]
class WorkflowResponse(BaseModel):
    workflow_id:str
    summary:str
    steps:List[WorkflowStep]
    parsed_plan:Dict[str,Any]
    coordinator_decision:Optional[str]=None
    agents_called:List[str]=[]
    planned_tool_calls:List[Dict[str,Any]]=[]
    mcp_tool_calls:List[Dict[str,Any]]=[]
    patient_context:Optional[Dict[str,Any]]=None
    created_records:Dict[str,int]={}
class SeedResponse(BaseModel):
    message:str
    users:int
    dependents:int
class WorkflowPlanRequest(BaseModel):
    user_id:int=Field(...,description='Use 1 after seeding demo data')
    prompt:str
class WorkflowPlanResponse(BaseModel):
    user_id:int
    prompt:str
    parsed_plan:Dict[str,Any]
    planned_tool_calls:List[Dict[str,Any]]
    approval_required:bool=True
class McpToolCallRequest(BaseModel):
    tool_name:str
    arguments:Dict[str,Any]={}
