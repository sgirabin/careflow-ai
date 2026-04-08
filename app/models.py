from sqlalchemy import Column,Integer,String,Text,DateTime,ForeignKey
from sqlalchemy.sql import func
from .db import Base
class User(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(100),nullable=False)
class Dependent(Base):
    __tablename__='dependents'
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False,index=True)
    name=Column(String(100),nullable=False,index=True)
    relation=Column(String(50),nullable=False)
    medical_context=Column(Text)
class Appointment(Base):
    __tablename__='appointments'
    id=Column(Integer,primary_key=True,index=True)
    dependent_id=Column(Integer,ForeignKey('dependents.id'),nullable=False,index=True)
    title=Column(String(200),nullable=False)
    start_time=Column(String(100),nullable=False)
    end_time=Column(String(100))
    status=Column(String(50),default='scheduled')
    external_ref=Column(String(100))
class Task(Base):
    __tablename__='tasks'
    id=Column(Integer,primary_key=True,index=True)
    dependent_id=Column(Integer,ForeignKey('dependents.id'),index=True)
    title=Column(String(200),nullable=False)
    due_time=Column(String(100))
    status=Column(String(50),default='open')
    external_ref=Column(String(100))
class Note(Base):
    __tablename__='notes'
    id=Column(Integer,primary_key=True,index=True)
    dependent_id=Column(Integer,ForeignKey('dependents.id'),index=True)
    title=Column(String(200),nullable=False)
    content=Column(Text,nullable=False)
class WorkflowRun(Base):
    __tablename__='workflow_runs'
    id=Column(Integer,primary_key=True,index=True)
    workflow_id=Column(String(100),nullable=False,unique=True,index=True)
    user_id=Column(Integer,ForeignKey('users.id'),nullable=False,index=True)
    prompt=Column(Text,nullable=False)
    dependent_name=Column(String(100))
    summary=Column(Text)
    status=Column(String(50),nullable=False,default='completed')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class ActionLog(Base):
    __tablename__='action_logs'
    id=Column(Integer,primary_key=True,index=True)
    workflow_id=Column(String(100),nullable=False,index=True)
    agent_name=Column(String(100),nullable=False)
    action_type=Column(String(100),nullable=False)
    action_input=Column(Text)
    action_output=Column(Text)
    status=Column(String(50),nullable=False,default='success')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
