from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'; PROCESSED=ROOT/'data/processed'
TABLES=['dates','courses','lessons','users','experiment_assignments','learning_events','quiz_results']
VIEWS=['user_metrics','cohort_retention','experiment_summary','course_summary','daily_activity','quiz_pairs']
def connect(db=':memory:'):
    con=sqlite3.connect(db)
    con.executescript((ROOT/'sql/schema.sql').read_text())
    for t in TABLES:
        df=pd.read_csv(RAW/f'{t}.csv')
        df.to_sql(t,con,if_exists='append',index=False)
    assert con.execute('PRAGMA foreign_key_check').fetchall()==[]
    con.executescript((ROOT/'sql/marts.sql').read_text())
    return con
def main():
    PROCESSED.mkdir(parents=True,exist_ok=True)
    with connect() as con:
      for v in VIEWS:
        df=pd.read_sql_query(f'SELECT * FROM {v}',con)
        df.to_csv(PROCESSED/f'{v}.csv',index=False);print(v,len(df))
if __name__=='__main__':main()
