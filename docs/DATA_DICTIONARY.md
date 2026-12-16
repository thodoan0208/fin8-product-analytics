# Data dictionary

All IDs and timestamps are generated; there are no names, email addresses or real records. Dates are ISO YYYY-MM-DD (day-level). SQL types and constraints are in sql/schema.sql.

## Source tables
| CSV | Grain / key | Columns and meaning |
|---|---|---|
| dates | one date / date | calendar day |
| courses | one course / course_id | course_name: topic |
| lessons | one lesson / lesson_id | course_id FK, lesson_order 1–4, lesson_name |
| users | one learner / user_id | signup_date, acquisition channel, device, synthetic age_band, assigned course_id |
| experiment_assignments | one assignment per learner / user_id | experiment_id, variant (Control or Treatment), assigned_date |
| learning_events | one event / event_id | user_id, event_date, session_id, event_type (session, lesson_started, lesson_completed), lesson_id (nullable for session) |
| quiz_results | one phase per learner/course / user_id+course_id+phase | phase pre/post, quiz_date, score 0–100 |

Schema relationships: users to events/quiz/assignment by user_id; courses to users/lessons/quiz by course_id; events to lessons by lesson_id; dates to signup/event/assignment/quiz dates. One course assigned per user in this simulation. Never directly join event and quiz facts without aggregation.

## Analytical marts
| CSV | Grain | Fields |
|---|---|---|
| user_metrics | learner | user source columns, variant, experiment_id, cohort_month, observed_days, eligible_d1/d7/d30 flags, activated_7, first_start, active_days_7, starts_7, completions_7, lessons_started/completed (through cutoff), starts_30/completions_30, retained_d1/d7/d30 flags |
| cohort_retention | signup month | signups, eligible and retained counts and rates at D1/D7/D30 |
| course_summary | course | eligible_users, starters, completers, lesson_starts, lesson_completions, both completion rates |
| daily_activity | calendar date | signups, dau, sessions, lesson_starts, lesson_completions |
| experiment_summary | variant | eligible_users, activated, retained_d7, activation_rate, d7_rate |
| quiz_pairs | learner/course pair | pre_score, post_score, score_gain, pre_date, post_date |
| user_segments | D7-eligible learner | user_id, cluster (model label), segment (descriptive tier) |

Reporting CSV files contain funnel counts and conversions, executive KPIs, channel summaries, experiment estimates, cluster diagnostics and profiles. JSON files record quiz estimates, experiment checks and software versions.
