import re
from datetime import datetime, timedelta
DEFAULT_START_TIME='09:00'
def _guess_dependent(text:str)->str:
    for alias in ['mom','mother','mum','dad','father']:
        if alias in text:
            return 'mom' if alias in ['mother','mum'] else ('dad' if alias=='father' else alias)
    return 'mom'
def _guess_title(text:str)->str:
    mappings={'cardiology':'Cardiology follow-up','blood test':'Blood test','checkup':'General checkup','check-up':'General checkup','physio':'Physiotherapy session','clinic':'Clinic visit'}
    for k,v in mappings.items():
        if k in text: return v
    return 'Medical follow-up'
def _extract_datetime(text:str)->str:
    m=re.search(r'(20\d{2}-\d{2}-\d{2})(?:[ t](\d{2}:\d{2}))?', text)
    if m: return f"{m.group(1)} {m.group(2) or DEFAULT_START_TIME}"
    today=datetime.utcnow().date(); weekdays={'monday':0,'tuesday':1,'wednesday':2,'thursday':3,'friday':4,'saturday':5,'sunday':6}
    for word,idx in weekdays.items():
        if word in text:
            days=(idx-today.weekday())%7
            if days==0: days=7
            target=today+timedelta(days=days)
            t='15:00' if 'afternoon' in text else '19:00' if 'evening' in text else '09:00'
            return f'{target.isoformat()} {t}'
    return f'{today.isoformat()} {DEFAULT_START_TIME}'
def _extract_tasks(text:str, appointment_time:str):
    tasks=[]
    task_map={'insurance card':'Bring insurance card','meds list':'Prepare meds list','medicine list':'Prepare meds list','medical reports':'Bring medical reports','water bottle':'Bring water bottle','fasting':'Start fasting before appointment'}
    for k,v in task_map.items():
        if k in text: tasks.append({'title':v,'due_time':appointment_time})
    for item in re.findall(r'remind me to ([^,\.]+)', text):
        c=item.strip().capitalize()
        if c and not any(c==x['title'] for x in tasks): tasks.append({'title':c,'due_time':appointment_time})
    return tasks
def _extract_note(original_prompt:str):
    for pattern in [r'save note (.+)', r'questions? for the doctor[:\- ]+(.+)', r'ask about (.+)']:
        m=re.search(pattern, original_prompt, flags=re.IGNORECASE)
        if m:
            content=re.split(r',?\s+and notify me\b|,?\s+notify me\b|,?\s+send (?:me )?(?:a )?telegram\b',m.group(1).strip(),flags=re.IGNORECASE)[0].strip(' ,.')
            return {'title':'Doctor questions','content':content}
    return None
def parse_prompt(prompt:str)->dict:
    normalized=' '.join(prompt.strip().split())
    text=normalized.lower(); start_time=_extract_datetime(text)
    return {'dependent_name':_guess_dependent(text),'appointment':{'title':_guess_title(text),'start_time':start_time},'tasks':_extract_tasks(text,start_time),'note':_extract_note(normalized),'notify_telegram': any(word in text for word in ['telegram','notify me','send message'])}
