from __future__ import annotations

from app.tools.task_tool import create_task
from app.tools.db_tool import log_action
class TaskAgent:
    name='TaskAgent'
    def run(self,db,workflow_id:str,dependent_id:int|None,title:str,due_time:str|None=None):
        result=create_task(db,dependent_id,title,due_time)
        log_action(db,workflow_id,self.name,'create_task',{'dependent_id':dependent_id,'title':title,'due_time':due_time},result)
        return result
