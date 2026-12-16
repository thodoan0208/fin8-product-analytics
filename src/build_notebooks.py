"""Generate notebooks and execute their Python code cells in a fresh namespace.
Not a hosted Colab or Jupyter-kernel execution."""
import json,contextlib,io,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SETUP="""from pathlib import Path
import os, sys
root = next((p for p in [Path.cwd(), Path.cwd().parent, Path('/content/fin8_product_analytics')] if (p/'src/pipeline.py').exists()), None)
assert root is not None, 'Extract the project ZIP and set working directory to the project root.'
os.chdir(root)
sys.path.insert(0,str(root))
import pandas as pd
import numpy as np
from src.pipeline import connect
P = root/'data/processed'
R = root/'reports'
"""
notebooks=[
('01_data_warehouse_quality.ipynb',[
('md','# FIN 8 — Data warehouse and quality\nSynthetic case study. Read the README and run the generator and pipeline first.'),
('code',SETUP),
('md','## Inspect source grains and SQL marts\nUse one row per user for cross-source KPIs. Never join raw events to raw quizzes.'),
('code',"""con = connect()
for t in ['users','learning_events','quiz_results','experiment_assignments','user_metrics']:
    print(t, con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0])
assert con.execute('PRAGMA foreign_key_check').fetchall() == []
u = pd.read_sql_query('SELECT * FROM user_metrics', con)
print(u[['user_id','signup_date','eligible_d7','activated_7','retained_d7']].head().to_string(index=False))
assert u.user_id.is_unique
"""),
('md','## Independent pandas check for activation\nCompare raw dates to derived SQL labels; the seventh-day maturity rule uses a conservative complete follow-up window.'),
('code',"""raw = pd.read_csv(root/'data/raw/learning_events.csv')
users = pd.read_csv(root/'data/raw/users.csv')
starts = raw[raw.event_type=='lesson_started'].merge(users[['user_id','signup_date']],on='user_id')
lag = (pd.to_datetime(starts.event_date)-pd.to_datetime(starts.signup_date)).dt.days
expected = set(starts.loc[lag.between(0,6),'user_id'])
assert expected == set(u.loc[u.activated_7==1,'user_id'])
print('Independent activation reconciliation: PASS')
con.close()
""")]),
('02_product_funnel_retention.ipynb',[
('md','# FIN 8 — Product funnel and retention\nAnalyze fictional behavior, not a real application. Run the pipeline and analysis first.'),
('code',SETUP),
('code',"""u = pd.read_csv(P/'user_metrics.csv')
m = u[u.eligible_d30==1]
stages = pd.Series({'Signup':len(m),'First lesson start':(m.starts_30>0).sum(),'First lesson completed':(m.completions_30>0).sum(),'Course completed':(m.completions_30==4).sum()})
print(pd.DataFrame({'users':stages,'share':stages/len(m)}).to_string())
assert stages.is_monotonic_decreasing
"""),
('md','## Exact-day cohort retention\nEach horizon has its own eligible population. A recent cohort does not get counted as churn prematurely.'),
('code',"""c = pd.read_csv(P/'cohort_retention.csv')
print(c[['cohort_month','eligible_d7','d7_rate','eligible_d30','d30_rate']].to_string(index=False))
for d in [1,7,30]:
    assert c[f'eligible_d{d}'].sum() == u[f'eligible_d{d}'].sum()
    assert c[f'retained_d{d}'].sum() == (u[f'eligible_d{d}']*u[f'retained_d{d}']).sum()
print('Cohort denominator reconciliation: PASS')
"""),
('code',"""print(pd.read_csv(R/'channel_summary.csv').to_string(index=False))
print(pd.read_csv(P/'course_summary.csv')[['course_name','course_completion_rate']].to_string(index=False))
""")]),
('03_experiment_quiz_segmentation.ipynb',[
('md','# FIN 8 — Experimentation, quiz analysis and segmentation\nAll results are synthetic. The randomized scenario is simulated; the matched pre/post score analysis is observational and selected.'),
('code',SETUP),
('code',"""from src.analyze import proportion_effect
ex = pd.read_csv(P/'experiment_summary.csv').set_index('variant')
effect = proportion_effect(ex.loc['Control'], ex.loc['Treatment'], 'activated')
recorded = pd.read_csv(R/'experiment_effects.csv').iloc[0]
assert np.isclose(effect['absolute_lift'],recorded.absolute_lift)
print(pd.DataFrame([effect]).to_string(index=False))
print((R/'experiment_checks.json').read_text())
"""),
('code',"""from scipy import stats
q = pd.read_csv(P/'quiz_pairs.csv')
r = stats.ttest_rel(q.post_score,q.pre_score)
print('Matched pairs:',len(q),'mean gain:',round(q.score_gain.mean(),2),'p:',r.pvalue)
print('Do not infer educational causal effect: post scores are observed only for selected completers.')
"""),
('code',"""u = pd.read_csv(P/'user_metrics.csv')
s = pd.read_csv(P/'user_segments.csv')
assert s.user_id.is_unique
assert set(s.user_id)==set(u.loc[u.eligible_d7==1,'user_id'])
print(pd.read_csv(R/'cluster_diagnostics.csv').to_string(index=False))
print(pd.read_csv(R/'segment_profiles.csv').to_string(index=False))
print('Segment profiles are exploratory, not predictive or production models.')
""")])]
def main():
 for name,cells in notebooks:
    ns={'__name__':'__notebook__'}; out=[]; count=0
    for kind,src in cells:
        if kind=='md':out.append({'cell_type':'markdown','metadata':{},'source':src.splitlines(keepends=True)})
        else:
            count+=1; buf=io.StringIO()
            with contextlib.redirect_stdout(buf):exec(compile(src,f'{name}:cell{count}','exec'),ns)
            out.append({'cell_type':'code','metadata':{},'execution_count':count,'source':src.splitlines(keepends=True),'outputs':[{'output_type':'stream','name':'stdout','text':buf.getvalue().splitlines(keepends=True)}] if buf.getvalue() else []})
    notebook={'cells':out,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':4}
    (ROOT/'notebooks'/name).write_text(json.dumps(notebook,indent=1,ensure_ascii=False))
    print(name, 'PASS',count,'Python code cells executed')
if __name__=='__main__':main()
