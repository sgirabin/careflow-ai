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
class SeedResponse(BaseModel):
    message:str
    users:int
    dependents:int
