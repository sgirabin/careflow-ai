from __future__ import annotations

from sqlalchemy.orm import Session
from app.models import Appointment
def create_calendar_event(db:Session,dependent_id:int,title:str,start_time:str,end_time:str|None=None):
    e=Appointment(dependent_id=dependent_id,title=title,start_time=start_time,end_time=end_time,status='scheduled',external_ref=f'cal-{dependent_id}-{title[:12].replace(" ","-").lower()}')
    db.add(e); db.commit(); db.refresh(e)
    return {'appointment_id':e.id,'title':e.title,'start_time':e.start_time,'end_time':e.end_time,'status':e.status,'external_ref':e.external_ref}
