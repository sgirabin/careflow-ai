from __future__ import annotations

from sqlalchemy.orm import Session
from app.models import Note
def save_note(db:Session,dependent_id:int|None,title:str,content:str):
    n=Note(dependent_id=dependent_id,title=title,content=content)
    db.add(n); db.commit(); db.refresh(n)
    return {'note_id':n.id,'title':n.title,'content_preview':content[:120]}
