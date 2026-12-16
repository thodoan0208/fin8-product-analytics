"""Generate deterministic, entirely fictional FIN 8 product data."""
from pathlib import Path
from datetime import date,timedelta
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'
START=date(2026,6,1); END=date(2026,11,30); N=5000; SEED=42
def generate(n=N,seed=SEED):
    rng=np.random.default_rng(seed)
    courses=pd.DataFrame([(1,'Budgeting Basics'),(2,'Saving & Goals'),(3,'Investment Literacy'),(4,'Financial Planning')],columns=['course_id','course_name'])
    lessons=pd.DataFrame([(c*100+i,c,i,title) for c in range(1,5) for i,title in enumerate(['Introduction','Core concepts','Practical scenario','Knowledge check'],1)],columns=['lesson_id','course_id','lesson_order','lesson_name'])
    users=[];assign=[];events=[];quiz=[]
    for uid in range(1,n+1):
        signup=START+timedelta(days=int(rng.integers(0,(END-START).days+1)))
        variant='Treatment' if rng.random()<.5 else 'Control'
        channel=rng.choice(['Organic','Referral','Paid Search','Social'],p=[.35,.2,.2,.25])
        device=rng.choice(['Android','iOS','Web'],p=[.49,.39,.12])
        age=rng.choice(['18–24','25–34','35+'],p=[.50,.35,.15])
        c=int(rng.integers(1,5)); users.append((uid,signup.isoformat(),channel,device,age,c));assign.append((uid,'onboarding_v1',variant,signup.isoformat()))
        remaining=(END-signup).days
        p=.60+(.075 if variant=='Treatment' else 0)+(.045 if channel=='Referral' else 0)-(.05 if channel=='Social' else 0)
        active=rng.random()<p
        days={0}; first=int(rng.integers(0,7)) if active else None
        if first is not None and first<=remaining:days.add(first)
        if active:
            for d,prob in [(1,.48),(7,.28),(14,.19),(30,.105)]:
                if d<=remaining and rng.random()<prob:days.add(d)
            for d in range(1,min(remaining,45)+1):
                if rng.random()<.13*np.exp(-d/26):days.add(d)
        else:
            for d in (1,7,30):
                if d<=remaining and rng.random()<.045:days.add(d)
        completed=0;started=set();done=set();pre=None;last_complete=None
        for d in sorted(days):
            dt=signup+timedelta(days=d); ds=dt.isoformat(); sid=f'{uid}-{d}'
            events.append((uid,ds,sid,'session',None))
            if not active or first is None or d<first or completed>=4:continue
            # First lesson starts on first activation day; later lesson progression is probabilistic.
            if d!=first and rng.random()>.76:continue
            lesson=c*100+completed+1
            if lesson not in started:
                events.append((uid,ds,sid,'lesson_started',lesson));started.add(lesson)
            if pre is None:
                pre=int(np.clip(np.rint(rng.normal(52,12)),0,100));quiz.append((uid,c,'pre',ds,pre))
            if rng.random()<.76:
                events.append((uid,ds,sid,'lesson_completed',lesson));done.add(lesson);completed+=1;last_complete=ds
        if completed>=2 and pre is not None and last_complete:
            post=int(np.clip(np.rint(pre+rng.normal(8+2*completed,9)),0,100));quiz.append((uid,c,'post',last_complete,post))
    return {
      'users':pd.DataFrame(users,columns=['user_id','signup_date','channel','device','age_band','course_id']),
      'courses':courses,'lessons':lessons,
      'learning_events':pd.DataFrame(events,columns=['user_id','event_date','session_id','event_type','lesson_id']).assign(lesson_id=lambda x:x.lesson_id.astype('Int64')).reset_index(names='event_id').assign(event_id=lambda x:x.event_id+1),
      'quiz_results':pd.DataFrame(quiz,columns=['user_id','course_id','phase','quiz_date','score']),
      'experiment_assignments':pd.DataFrame(assign,columns=['user_id','experiment_id','variant','assigned_date']),
      'dates':pd.DataFrame({'date':pd.date_range(START,END).strftime('%Y-%m-%d')})}
def main():
    RAW.mkdir(parents=True,exist_ok=True)
    for name,df in generate().items():
        df.to_csv(RAW/f'{name}.csv',index=False);print(name,len(df))
if __name__=='__main__':main()
