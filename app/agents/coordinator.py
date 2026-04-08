import uuid
from app.agents.scheduler_agent import SchedulerAgent
from app.agents.task_agent import TaskAgent
from app.agents.notes_agent import NotesAgent
from app.tools.db_tool import create_workflow_run,finish_workflow_run,find_dependent_by_name,log_action
class CoordinatorAgent:
    name='CoordinatorAgent'
    def __init__(self):
        self.scheduler=SchedulerAgent(); self.task_agent=TaskAgent(); self.notes_agent=NotesAgent()
    def run(self,db,user_id:int,prompt:str,parsed_plan:dict):
        workflow_id=str(uuid.uuid4())
        create_workflow_run(db,workflow_id,user_id,prompt,parsed_plan.get('dependent_name'))
        log_action(db,workflow_id,self.name,'plan_workflow',{'prompt':prompt},parsed_plan)
        dependent=find_dependent_by_name(db,user_id,parsed_plan['dependent_name'])
        if not dependent:
            finish_workflow_run(db,workflow_id,f"Dependent '{parsed_plan['dependent_name']}' not found",status='failed')
            raise ValueError(f"Dependent '{parsed_plan['dependent_name']}' not found. Seed demo data first.")
        steps=[]
        if parsed_plan.get('appointment'):
            appt=self.scheduler.run(db,workflow_id,dependent.id,parsed_plan['appointment']['title'],parsed_plan['appointment']['start_time'])
            steps.append({'agent':self.scheduler.name,'action':'create appointment','result':appt})
        for task in parsed_plan.get('tasks',[]):
            res=self.task_agent.run(db,workflow_id,dependent.id,task['title'],task.get('due_time'))
            steps.append({'agent':self.task_agent.name,'action':'create task','result':res})
        if parsed_plan.get('note'):
            res=self.notes_agent.run(db,workflow_id,dependent.id,parsed_plan['note']['title'],parsed_plan['note']['content'])
            steps.append({'agent':self.notes_agent.name,'action':'save note','result':res})
        summary=f"Completed {len(steps)} actions for {dependent.name} ({dependent.relation})"
        finish_workflow_run(db,workflow_id,summary,status='completed')
        return {'workflow_id':workflow_id,'summary':summary,'steps':steps,'parsed_plan':parsed_plan}
