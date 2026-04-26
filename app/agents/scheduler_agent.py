from __future__ import annotations

from app.tools.calendar_tool import create_calendar_event
from app.tools.db_tool import log_action
class SchedulerAgent:
    name='SchedulerAgent'
    def run(self,db,workflow_id:str,dependent_id:int,title:str,start_time:str,end_time:str|None=None):
        result=create_calendar_event(db,dependent_id,title,start_time,end_time)
        log_action(db,workflow_id,self.name,'create_calendar_event',{'dependent_id':dependent_id,'title':title,'start_time':start_time,'end_time':end_time},result)
        return result
