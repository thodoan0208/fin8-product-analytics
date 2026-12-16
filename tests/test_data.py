import unittest
from pathlib import Path
import pandas as pd
import numpy as np
from src.pipeline import connect, PROCESSED, RAW
from src.generate import generate
class TestFIN8(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con=connect()
        cls.m=pd.read_sql_query('SELECT * FROM user_metrics',cls.con)
        cls.e=pd.read_csv(RAW/'learning_events.csv');cls.u=pd.read_csv(RAW/'users.csv')
    @classmethod
    def tearDownClass(cls):cls.con.close()
    def test_01_population(self): self.assertEqual(len(self.m),5000);self.assertTrue(self.m.user_id.is_unique)
    def test_02_fk(self): self.assertEqual(self.con.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_03_no_events_before_signup(self):
        x=self.e.merge(self.u[['user_id','signup_date']],on='user_id');self.assertTrue((x.event_date>=x.signup_date).all())
    def test_04_cutoff(self):self.assertTrue((self.e.event_date<='2026-11-30').all())
    def test_05_event_id(self):self.assertTrue(self.e.event_id.is_unique)
    def test_06_one_session_per_day(self):
        s=self.e[self.e.event_type=='session'];self.assertFalse(s.duplicated(['user_id','event_date']).any())
    def test_07_valid_session(self):
        s=set(self.e.loc[self.e.event_type=='session','session_id']);self.assertTrue(set(self.e.session_id)<=s)
    def test_08_no_duplicate_milestone(self):
        a=self.e[self.e.event_type!='session'];self.assertFalse(a.duplicated(['user_id','lesson_id','event_type']).any())
    def test_09_complete_after_start(self):
        st=self.e[self.e.event_type=='lesson_started'];co=self.e[self.e.event_type=='lesson_completed']
        p=co.merge(st[['user_id','lesson_id','event_date']],on=['user_id','lesson_id'],how='left',suffixes=('_complete','_start'))
        self.assertTrue(p.event_date_start.notna().all());self.assertTrue((p.event_date_complete>=p.event_date_start).all())
    def test_10_lesson_belongs_to_course(self):
        a=self.e[self.e.lesson_id.notna()].merge(pd.read_csv(RAW/'lessons.csv')[['lesson_id','course_id']],on='lesson_id').merge(self.u[['user_id','course_id']],on='user_id',suffixes=('_lesson','_user'))
        self.assertTrue((a.course_id_lesson==a.course_id_user).all())
    def test_11_assignment_complete(self):
        a=pd.read_csv(RAW/'experiment_assignments.csv');self.assertEqual(len(a),len(self.u));self.assertTrue(a.user_id.is_unique);self.assertEqual(set(a.variant),{'Control','Treatment'})
        self.assertTrue((a.merge(self.u,on='user_id').assigned_date==a.merge(self.u,on='user_id').signup_date).all())
    def test_12_eligibility(self):
        for d in [1,7,30]:self.assertTrue((self.m[f'eligible_d{d}']==(self.m.observed_days>=d)).all())
    def test_13_activation_independent(self):
        a=self.e[self.e.event_type=='lesson_started'].merge(self.u[['user_id','signup_date']],on='user_id')
        lag=(pd.to_datetime(a.event_date)-pd.to_datetime(a.signup_date)).dt.days
        self.assertEqual(set(self.m.loc[self.m.activated_7==1,'user_id']),set(a.loc[lag.between(0,6),'user_id']))
    def test_14_retention_independent(self):
        a=self.e[self.e.event_type=='session'].merge(self.u[['user_id','signup_date']],on='user_id')
        lag=(pd.to_datetime(a.event_date)-pd.to_datetime(a.signup_date)).dt.days
        for d in [1,7,30]:self.assertEqual(set(self.m.loc[self.m[f'retained_d{d}']==1,'user_id']),set(a.loc[lag==d,'user_id']))
    def test_15_course_counts(self):
        self.assertTrue((self.m.completions_30<=self.m.starts_30).all());self.assertTrue(self.m.starts_30.between(0,4).all())
    def test_16_quiz_pairs(self):
        q=pd.read_csv(RAW/'quiz_results.csv');self.assertTrue(q.score.between(0,100).all())
        p=pd.read_csv(PROCESSED/'quiz_pairs.csv');self.assertTrue((p.post_date>=p.pre_date).all());self.assertEqual(len(p),int((q.phase=='post').sum()))
    def test_17_cohort_reconciliation(self):
        c=pd.read_csv(PROCESSED/'cohort_retention.csv');self.assertEqual(c.signups.sum(),len(self.m))
        for d in [1,7,30]:
            self.assertEqual(c[f'eligible_d{d}'].sum(),self.m[f'eligible_d{d}'].sum())
            self.assertEqual(c[f'retained_d{d}'].sum(),(self.m[f'eligible_d{d}']*self.m[f'retained_d{d}']).sum())
    def test_18_daily_reconciliation(self):
        d=pd.read_csv(PROCESSED/'daily_activity.csv');self.assertEqual(len(d),183);self.assertEqual(d.signups.sum(),5000);self.assertEqual(d.sessions.sum(),int((self.e.event_type=='session').sum()))
    def test_19_experiment_reconciliation(self):
        x=pd.read_csv(PROCESSED/'experiment_summary.csv');m=self.m[self.m.eligible_d7==1];self.assertEqual(x.eligible_users.sum(),len(m));self.assertEqual(x.activated.sum(),m.activated_7.sum())
    def test_20_determinism(self):
        a=generate(n=40);b=generate(n=40)
        for k in a:pd.testing.assert_frame_equal(a[k],b[k])
if __name__=='__main__':unittest.main()
