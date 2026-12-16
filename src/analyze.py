from pathlib import Path
import json,platform
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import scipy,sklearn
ROOT=Path(__file__).resolve().parents[1]; P=ROOT/'data/processed'; R=ROOT/'reports'; A=ROOT/'assets'
def proportion_effect(c,t,field):
    n0,n1=int(c.eligible_users),int(t.eligible_users); x0,x1=int(c[field]),int(t[field])
    p0,p1=x0/n0,x1/n1; delta=p1-p0; pool=(x0+x1)/(n0+n1)
    se0=np.sqrt(pool*(1-pool)*(1/n0+1/n1)); se=np.sqrt(p0*(1-p0)/n0+p1*(1-p1)/n1)
    return dict(metric=field,control_n=n0,treatment_n=n1,control_success=x0,treatment_success=x1,control_rate=p0,treatment_rate=p1,absolute_lift=delta,relative_lift=delta/p0 if p0 else None,ci_low=delta-1.96*se,ci_high=delta+1.96*se,p_value=2*stats.norm.sf(abs(delta/se0)) if se0 else 1.)
def main():
    R.mkdir(exist_ok=True);A.mkdir(exist_ok=True)
    u=pd.read_csv(P/'user_metrics.csv');c=pd.read_csv(P/'cohort_retention.csv');course=pd.read_csv(P/'course_summary.csv'); daily=pd.read_csv(P/'daily_activity.csv');q=pd.read_csv(P/'quiz_pairs.csv');ex=pd.read_csv(P/'experiment_summary.csv').set_index('variant')
    e=u[u.eligible_d7==1].copy(); m30=u[u.eligible_d30==1]
    assert len(e)>0 and len(m30)>0
    def rate(n,d):return n/d if d else np.nan
    kpi=[
     ('Signups',len(u),None,None,'All signups'),
     ('Activation (D0–D6)',rate(e.activated_7.sum(),len(e)),int(e.activated_7.sum()),len(e),'D7-mature users'),
     ('Exact D1 retention',rate((u.eligible_d1*u.retained_d1).sum(),u.eligible_d1.sum()),int((u.eligible_d1*u.retained_d1).sum()),int(u.eligible_d1.sum()),'D1-mature users'),
     ('Exact D7 retention',rate(e.retained_d7.sum(),len(e)),int(e.retained_d7.sum()),len(e),'D7-mature users'),
     ('Exact D30 retention',rate(m30.retained_d30.sum(),len(m30)),int(m30.retained_d30.sum()),len(m30),'D30-mature users'),
     ('30-day lesson completion',rate(m30.completions_30.sum(),m30.starts_30.sum()),int(m30.completions_30.sum()),int(m30.starts_30.sum()),'Distinct user-lesson starts'),
     ('30-day course completion',rate((m30.completions_30==4).sum(),(m30.starts_30>0).sum()),int((m30.completions_30==4).sum()),int((m30.starts_30>0).sum()),'D30-mature course starters'),
     ('Active days in first 7 days',e.active_days_7.mean(),None,len(e),'D7-mature users'),
     ('Mean paired quiz gain',q.score_gain.mean(),None,len(q),'Pre/post pair sample; score points')]
    pd.DataFrame(kpi,columns=['metric','value','numerator','denominator','population']).to_csv(R/'executive_kpis.csv',index=False)
    ab=pd.DataFrame([proportion_effect(ex.loc['Control'],ex.loc['Treatment'],'activated'),proportion_effect(ex.loc['Control'],ex.loc['Treatment'],'retained_d7')]);ab.to_csv(R/'experiment_effects.csv',index=False)
    srm=stats.chisquare(u.variant.value_counts().reindex(['Control','Treatment']).to_numpy())
    gain=q.score_gain; n=len(gain); se=stats.sem(gain);ci=stats.t.interval(.95,n-1,loc=gain.mean(),scale=se)
    qt=stats.ttest_rel(q.post_score,q.pre_score)
    quiz={'pairs':n,'pre_mean':q.pre_score.mean(),'post_mean':q.post_score.mean(),'gain_mean':gain.mean(),'ci_low':ci[0],'ci_high':ci[1],'paired_t_p':qt.pvalue,'interpretation':'Selected matched completers; descriptive association, not causal learning impact.'}
    (R/'quiz_analysis.json').write_text(json.dumps(quiz,indent=2))
    (R/'experiment_checks.json').write_text(json.dumps({'all_assignments':len(u),'control':int((u.variant=='Control').sum()),'treatment':int((u.variant=='Treatment').sum()),'srm_p':srm.pvalue,'primary':'activation D0-D6','guardrail':'exact D7 retention; exploratory CI, no formal noninferiority test'},indent=2))
    features=['active_days_7','starts_7','completions_7'];x=StandardScaler().fit_transform(e[features])
    scores=[]
    for k in range(2,6):
        fit=KMeans(n_clusters=k,n_init=10,random_state=42).fit(x);scores.append((k,silhouette_score(x,fit.labels_,sample_size=min(2000,len(x)),random_state=42),fit.inertia_))
    diag=pd.DataFrame(scores,columns=['k','silhouette','inertia']);diag.to_csv(R/'cluster_diagnostics.csv',index=False)
    k=int(diag.sort_values(['silhouette','k'],ascending=[False,True]).iloc[0].k)
    model=KMeans(n_clusters=k,n_init=10,random_state=42).fit(x);e['cluster']=model.labels_
    p=e.groupby('cluster').agg(users=('user_id','size'),active_days_7=('active_days_7','mean'),starts_7=('starts_7','mean'),completions_7=('completions_7','mean'),activation_rate=('activated_7','mean'),d7_retention=('retained_d7','mean')).reset_index().sort_values('completions_7')
    p['segment']= [f'Engagement tier {i+1}' for i in range(len(p))]
    p.to_csv(R/'segment_profiles.csv',index=False);e[['user_id','cluster']].merge(p[['cluster','segment']],on='cluster').to_csv(P/'user_segments.csv',index=False)
    funnel=pd.DataFrame({'stage':['Signup','First lesson start','First lesson complete','Course complete'],'users':[len(m30),int((m30.starts_30>0).sum()),int((m30.completions_30>0).sum()),int((m30.completions_30==4).sum())]})
    funnel['share_of_signups']=funnel.users/len(m30);funnel['step_conversion']=funnel.users/funnel.users.shift(1);funnel.to_csv(R/'funnel_30d.csv',index=False)
    chan=e.groupby('channel').agg(users=('user_id','size'),activated=('activated_7','sum'),retained_d7=('retained_d7','sum')).reset_index();chan['activation_rate']=chan.activated/chan.users;chan['d7_rate']=chan.retained_d7/chan.users;chan.to_csv(R/'channel_summary.csv',index=False)
    # Two-panel visual: based on generated, SQL-backed outputs, not a BI-native screenshot.
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained');fig.patch.set_facecolor('#f0f5f5')
    fig.suptitle('FIN 8 | Learning analytics — simulated data',fontsize=18,fontweight='bold',color='#143044')
    ax=axs[0,0];ax.plot(pd.to_datetime(daily.date),daily.dau,color='#168469');ax.set_title('Daily active users');ax.tick_params(axis='x',rotation=25)
    ax=axs[0,1];xpos=np.arange(6);ax.plot(xpos,c.d1_rate*100,'o-',label='D1',color='#22577a');ax.plot(xpos,c.d7_rate*100,'o-',label='D7',color='#168469');ax.plot(xpos,c.d30_rate*100,'o-',label='D30',color='#b0783d');ax.set_xticks(xpos,c.cohort_month,rotation=25);ax.set_ylabel('% eligible signups');ax.set_title('Exact-day cohort retention');ax.legend(frameon=False)
    ax=axs[1,0];ax.bar(ex.index,ex.activation_rate*100,color=['#54758a','#168469']);ax.set_title('Experiment: D0–D6 activation');ax.set_ylabel('% D7-mature assigned users')
    ax=axs[1,1];ax.barh(course.course_name,course.course_completion_rate*100,color='#168469');ax.set_title('30-day course completion');ax.set_xlabel('% D30-mature starters')
    for ax in axs.flat:ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    fig.savefig(A/'dashboard_preview.png',dpi=150);plt.close(fig)
    (R/'versions.json').write_text(json.dumps({'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'scikit-learn':sklearn.__version__,'matplotlib':matplotlib.__version__},indent=2))
    print(pd.read_csv(R/'executive_kpis.csv').to_string(index=False));print(ab.to_string(index=False));print('Selected K',k,'SRM p',srm.pvalue)
if __name__=='__main__':main()
