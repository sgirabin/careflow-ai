from sqlalchemy.orm import Session
from app.models import User,Dependent
def seed_demo_data(db:Session):
    if not db.query(User).filter(User.id==1).first(): db.add(User(id=1,name='Demo User')); db.commit()
    entries=[{'id':1,'user_id':1,'name':'mom','relation':'mother','medical_context':'Hypertension, regular cardiology follow-up.'},{'id':2,'user_id':1,'name':'dad','relation':'father','medical_context':'Diabetes, needs blood test reminders.'}]
    for row in entries:
        if not db.query(Dependent).filter(Dependent.id==row['id']).first(): db.add(Dependent(**row))
    db.commit(); return {'message':'Demo data ready','users':db.query(User).count(),'dependents':db.query(Dependent).count()}
