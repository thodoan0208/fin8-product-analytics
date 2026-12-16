# Metric contract
Analysis cutoff 2026-11-30 inclusive. D0 = signup calendar date. A user eligible at horizon h has cutoff minus signup date >= h. Sessions are explicit session events, not arbitrary event rows. All data is synthetic.

| KPI | Numerator | Denominator / window |
|---|---|---|
| Signups | Count of user IDs | All signup users |
| Activation | Users with first lesson start on D0–D6 | D7-eligible users (conservative full follow-up) |
| D1, D7, D30 retention | Users with at least one session exactly on D1, D7, D30 | Users eligible at respective horizon; not rolling retention |
| 30-day lesson completion | Sum distinct user-lesson completions D0–D30 | Sum distinct user-lesson starts D0–D30 among D30-eligible users |
| 30-day course completion | Users completing all 4 distinct lessons D0–D30 | D30-eligible users with ≥1 lesson start D0–D30 |
| 30-day funnel | Signup → any start → any completion → 4 completed lessons | Same D30-eligible signup cohort; show both signup share and adjacent stage conversion |
| Learning engagement | Sum active session days in D0–D6 | D7-eligible users |
| Paired quiz gain | Sum post minus pre score | Matched pre/post learners with post date ≥ pre date (selected sample) |
| DAU | Distinct session users per date | Daily count, not additive across dates |
| Experiment lift | Treatment proportion − control proportion | D7-eligible assigned users in each arm, not just activated users |

Zero denominator produces blank/NULL. For multi-month rates use sums of numerator and denominator, never unweighted average of percentages. Use points (0–100) for quiz gain and percentage points for rate differences.
