from __future__ import annotations

from app.tools.notes_tool import save_note
from app.tools.db_tool import log_action
class NotesAgent:
    name='NotesAgent'
    def run(self,db,workflow_id:str,dependent_id:int|None,title:str,content:str):
        result=save_note(db,dependent_id,title,content)
        log_action(db,workflow_id,self.name,'save_note',{'dependent_id':dependent_id,'title':title,'content':content},result)
        return result
