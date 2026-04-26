import uuid
from app.agents.notes_agent import NotesAgent
from app.agents.scheduler_agent import SchedulerAgent
from app.agents.task_agent import TaskAgent
from app.mcp.registry import call_tool, plan_tool_calls
from app.tools.db_tool import create_workflow_run,finish_workflow_run,find_dependent_by_name,log_action


class CoordinatorAgent:
    name='CoordinatorAgent'
    def __init__(self):
        self.scheduler=SchedulerAgent(); self.task_agent=TaskAgent(); self.notes_agent=NotesAgent()
    def run(self,db,user_id:int,prompt:str,parsed_plan:dict):
        workflow_id=str(uuid.uuid4())
        create_workflow_run(db,workflow_id,user_id,prompt,parsed_plan.get('dependent_name'))
        log_action(db,workflow_id,self.name,'plan_workflow',{'prompt':prompt},parsed_plan)
        planned_calls=plan_tool_calls(user_id,parsed_plan)
        dependent=find_dependent_by_name(db,user_id,parsed_plan['dependent_name'])
        if not dependent:
            finish_workflow_run(db,workflow_id,f"Dependent '{parsed_plan['dependent_name']}' not found",status='failed')
            raise ValueError(f"Dependent '{parsed_plan['dependent_name']}' not found. Seed demo data first.")
        steps=[]; mcp_tool_calls=[]; agents_called=[self.name]
        patient_context=call_tool(db,'patient.get_context',{'user_id':user_id,'dependent_name':parsed_plan['dependent_name']})
        log_action(db,workflow_id,self.name,'mcp:patient.get_context',{'user_id':user_id,'dependent_name':parsed_plan['dependent_name']},patient_context)
        mcp_tool_calls.append({'agent':self.name,'tool':'patient.get_context','status':'success','input':{'user_id':user_id,'dependent_name':parsed_plan['dependent_name']},'output':patient_context})
        if parsed_plan.get('appointment'):
            agents_called.append(self.scheduler.name)
            appt=call_tool(db,'calendar.create_event',{'dependent_id':dependent.id,'title':parsed_plan['appointment']['title'],'start_time':parsed_plan['appointment']['start_time']})
            log_action(db,workflow_id,self.scheduler.name,'mcp:calendar.create_event',{'dependent_id':dependent.id,'title':parsed_plan['appointment']['title'],'start_time':parsed_plan['appointment']['start_time']},appt)
            mcp_tool_calls.append({'agent':self.scheduler.name,'tool':'calendar.create_event','status':'success','input':{'dependent_id':dependent.id,'title':parsed_plan['appointment']['title'],'start_time':parsed_plan['appointment']['start_time']},'output':appt})
            steps.append({'agent':self.scheduler.name,'action':'create appointment','result':appt})
        for task in parsed_plan.get('tasks',[]):
            if self.task_agent.name not in agents_called: agents_called.append(self.task_agent.name)
            res=call_tool(db,'tasks.create_task',{'dependent_id':dependent.id,'title':task['title'],'due_time':task.get('due_time')})
            log_action(db,workflow_id,self.task_agent.name,'mcp:tasks.create_task',{'dependent_id':dependent.id,'title':task['title'],'due_time':task.get('due_time')},res)
            mcp_tool_calls.append({'agent':self.task_agent.name,'tool':'tasks.create_task','status':'success','input':{'dependent_id':dependent.id,'title':task['title'],'due_time':task.get('due_time')},'output':res})
            steps.append({'agent':self.task_agent.name,'action':'create task','result':res})
        if parsed_plan.get('note'):
            agents_called.append(self.notes_agent.name)
            res=call_tool(db,'notes.save_note',{'dependent_id':dependent.id,'title':parsed_plan['note']['title'],'content':parsed_plan['note']['content']})
            log_action(db,workflow_id,self.notes_agent.name,'mcp:notes.save_note',{'dependent_id':dependent.id,'title':parsed_plan['note']['title'],'content':parsed_plan['note']['content']},res)
            mcp_tool_calls.append({'agent':self.notes_agent.name,'tool':'notes.save_note','status':'success','input':{'dependent_id':dependent.id,'title':parsed_plan['note']['title'],'content':parsed_plan['note']['content']},'output':res})
            steps.append({'agent':self.notes_agent.name,'action':'save note','result':res})
        if parsed_plan.get('notify_telegram'):
            message=f"CareFlow completed {len(steps)} care actions for {dependent.name}. Appointment: {parsed_plan.get('appointment',{}).get('title','none')} at {parsed_plan.get('appointment',{}).get('start_time','not set')}."
            res=call_tool(db,'telegram.send_message',{'text':message})
            log_action(db,workflow_id,'NotificationAgent','mcp:telegram.send_message',{'text':message},res,status='success' if res.get('status') in ['sent','fallback'] else 'failed')
            mcp_tool_calls.append({'agent':'NotificationAgent','tool':'telegram.send_message','status':res.get('status','success'),'input':{'text':message},'output':res})
            agents_called.append('NotificationAgent')
            steps.append({'agent':'NotificationAgent','action':'send telegram notification','result':res})
        summary=f"Completed {len(steps)} actions for {dependent.name} ({dependent.relation})"
        finish_workflow_run(db,workflow_id,summary,status='completed')
        created_records={'appointments':1 if parsed_plan.get('appointment') else 0,'tasks':len(parsed_plan.get('tasks',[])),'notes':1 if parsed_plan.get('note') else 0,'notifications':1 if parsed_plan.get('notify_telegram') else 0}
        return {'workflow_id':workflow_id,'summary':summary,'steps':steps,'parsed_plan':parsed_plan,'coordinator_decision':'Appointment + reminder + note + notification workflow' if parsed_plan.get('notify_telegram') else 'Care workflow planned from request','agents_called':agents_called,'planned_tool_calls':planned_calls,'mcp_tool_calls':mcp_tool_calls,'patient_context':patient_context,'created_records':created_records}
