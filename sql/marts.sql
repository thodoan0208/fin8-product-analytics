-- Fixed analysis cutoff: last date in the complete date dimension.
CREATE VIEW user_metrics AS
WITH event_agg AS (
 SELECT u.user_id,
 MIN(CASE WHEN e.event_type='lesson_started' THEN e.event_date END) AS first_start,
 COUNT(DISTINCT CASE WHEN e.event_type='session' AND julianday(e.event_date)-julianday(u.signup_date) BETWEEN 0 AND 6 THEN e.event_date END) AS active_days_7,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_started' AND julianday(e.event_date)-julianday(u.signup_date) BETWEEN 0 AND 6 THEN e.lesson_id END) AS starts_7,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_completed' AND julianday(e.event_date)-julianday(u.signup_date) BETWEEN 0 AND 6 THEN e.lesson_id END) AS completions_7,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_started' THEN e.lesson_id END) AS lessons_started,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_completed' THEN e.lesson_id END) AS lessons_completed,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_started' AND julianday(e.event_date)-julianday(u.signup_date) BETWEEN 0 AND 30 THEN e.lesson_id END) AS starts_30,
 COUNT(DISTINCT CASE WHEN e.event_type='lesson_completed' AND julianday(e.event_date)-julianday(u.signup_date) BETWEEN 0 AND 30 THEN e.lesson_id END) AS completions_30,
 MAX(CASE WHEN e.event_type='session' AND julianday(e.event_date)-julianday(u.signup_date)=1 THEN 1 ELSE 0 END) AS retained_d1,
 MAX(CASE WHEN e.event_type='session' AND julianday(e.event_date)-julianday(u.signup_date)=7 THEN 1 ELSE 0 END) AS retained_d7,
 MAX(CASE WHEN e.event_type='session' AND julianday(e.event_date)-julianday(u.signup_date)=30 THEN 1 ELSE 0 END) AS retained_d30
 FROM users u LEFT JOIN learning_events e ON e.user_id=u.user_id GROUP BY u.user_id
), cut AS (SELECT MAX(date) AS cutoff FROM dates)
SELECT u.*, a.variant,a.experiment_id, substr(u.signup_date,1,7) AS cohort_month,
 CAST(julianday(cut.cutoff)-julianday(u.signup_date) AS INTEGER) AS observed_days,
 CASE WHEN julianday(cut.cutoff)-julianday(u.signup_date)>=1 THEN 1 ELSE 0 END AS eligible_d1,
 CASE WHEN julianday(cut.cutoff)-julianday(u.signup_date)>=7 THEN 1 ELSE 0 END AS eligible_d7,
 CASE WHEN julianday(cut.cutoff)-julianday(u.signup_date)>=30 THEN 1 ELSE 0 END AS eligible_d30,
 CASE WHEN julianday(e.first_start)-julianday(u.signup_date) BETWEEN 0 AND 6 THEN 1 ELSE 0 END AS activated_7,
 e.first_start,e.active_days_7,e.starts_7,e.completions_7,e.lessons_started,e.lessons_completed,e.starts_30,e.completions_30,e.retained_d1,e.retained_d7,e.retained_d30
FROM users u JOIN experiment_assignments a USING(user_id) JOIN event_agg e USING(user_id) CROSS JOIN cut;
CREATE VIEW cohort_retention AS
SELECT cohort_month,COUNT(*) AS signups,
 SUM(eligible_d1) AS eligible_d1,SUM(eligible_d1*retained_d1) AS retained_d1,
 SUM(eligible_d7) AS eligible_d7,SUM(eligible_d7*retained_d7) AS retained_d7,
 SUM(eligible_d30) AS eligible_d30,SUM(eligible_d30*retained_d30) AS retained_d30,
 1.0*SUM(eligible_d1*retained_d1)/NULLIF(SUM(eligible_d1),0) AS d1_rate,
 1.0*SUM(eligible_d7*retained_d7)/NULLIF(SUM(eligible_d7),0) AS d7_rate,
 1.0*SUM(eligible_d30*retained_d30)/NULLIF(SUM(eligible_d30),0) AS d30_rate
FROM user_metrics GROUP BY cohort_month;
CREATE VIEW experiment_summary AS
SELECT variant, COUNT(*) AS eligible_users, SUM(activated_7) AS activated,
 SUM(retained_d7) AS retained_d7, AVG(activated_7*1.0) AS activation_rate, AVG(retained_d7*1.0) AS d7_rate
FROM user_metrics WHERE eligible_d7=1 GROUP BY variant;
CREATE VIEW course_summary AS
SELECT c.course_id,c.course_name,COUNT(*) AS eligible_users, SUM(CASE WHEN m.starts_30>0 THEN 1 ELSE 0 END) AS starters,
 SUM(CASE WHEN m.completions_30=4 THEN 1 ELSE 0 END) AS completers,
 SUM(starts_30) AS lesson_starts,SUM(completions_30) AS lesson_completions,
 1.0*SUM(completions_30)/NULLIF(SUM(starts_30),0) AS lesson_completion_rate,
 1.0*SUM(CASE WHEN m.completions_30=4 THEN 1 ELSE 0 END)/NULLIF(SUM(CASE WHEN m.starts_30>0 THEN 1 ELSE 0 END),0) AS course_completion_rate
FROM courses c JOIN user_metrics m USING(course_id) WHERE eligible_d30=1 GROUP BY c.course_id,c.course_name;
CREATE VIEW daily_activity AS
WITH e AS (SELECT event_date,COUNT(DISTINCT CASE WHEN event_type='session' THEN user_id END) AS dau,
 COUNT(DISTINCT CASE WHEN event_type='session' THEN session_id END) AS sessions,
 SUM(CASE WHEN event_type='lesson_started' THEN 1 ELSE 0 END) AS lesson_starts,
 SUM(CASE WHEN event_type='lesson_completed' THEN 1 ELSE 0 END) AS lesson_completions
 FROM learning_events GROUP BY event_date),
 s AS (SELECT signup_date,COUNT(*) AS signups FROM users GROUP BY signup_date)
SELECT d.date,COALESCE(s.signups,0) AS signups,COALESCE(e.dau,0) AS dau,COALESCE(e.sessions,0) AS sessions,
 COALESCE(e.lesson_starts,0) AS lesson_starts,COALESCE(e.lesson_completions,0) AS lesson_completions
FROM dates d LEFT JOIN e ON d.date=e.event_date LEFT JOIN s ON d.date=s.signup_date;
CREATE VIEW quiz_pairs AS
SELECT pre.user_id,pre.course_id,pre.score AS pre_score,post.score AS post_score,post.score-pre.score AS score_gain,
 pre.quiz_date AS pre_date,post.quiz_date AS post_date
FROM quiz_results pre JOIN quiz_results post ON pre.user_id=post.user_id AND pre.course_id=post.course_id
WHERE pre.phase='pre' AND post.phase='post' AND post.quiz_date>=pre.quiz_date;
