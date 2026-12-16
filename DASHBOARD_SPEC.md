# FIN 8 Power BI — 4-page blueprint

Use Dark Navy (#0B172B) and Emerald (#22B88A), light text and high contrast. Import processed CSVs and reports CSVs via Get Data > Text/CSV. Use integer IDs and flags, dates as Date, rates decimal, then format rate measures as Percentage and quiz/lift as decimal points. Do not import raw facts for this dashboard. 

## Model
Main table user_metrics, one row per learner. Import courses from data/raw and connect courses[course_id] 1:* user_metrics[course_id] (single direction). Import quiz_pairs and user_segments; each has one row per participating user in this simulation. If joining, merge segment label into user_metrics with a left join in Power Query (missing = Not eligible), and relate user_metrics[ user_id ] 1:* quiz_pairs[user_id], single direction, so user slicers filter quiz pairs. Avoid many-to-many relationships. Import daily_activity and reports/experiment_effects as disconnected report tables. Keep daily chart and fixed global experiment effect independent of signup slicers; label them explicitly. Use user_metrics for cohort and course rate visuals to preserve filters. Create each DAX measure from measures.dax; test against the unfiltered report values.

## Pages
| Page | Visuals | Fields |
|---|---|---|
| 1 Executive overview | 6 KPI cards, line chart, channel comparison | Signups, Activation, D7, D30, Course Completion, Mean Paired Quiz Gain; daily_activity date and dau (global); channel vs Activation Rate |
| 2 Activation & retention | funnel, cohort matrix, channel/device bars | Mature D30 Signups → Course Starters → First Completion → Course Completers; cohort_month rows with D1/D7/D30 measures; channel/device vs D7 |
| 3 Learning | course completion bar, paired quiz cards, engagement chart | course_name vs Lesson/Course Completion Rate; Mean Paired Quiz Gain, Paired Learners; cohort_month vs Avg Active Days |
| 4 Experiment & segmentation | variant bars, effect table, segment profile | variant vs Activation and D7; experiment_effects absolute_lift, ci_low/high, p_value (fixed global); segment vs counts, D7, active days |

Slicers: cohort month, channel, device, course on pages 1–3 only; no variant slicer on experiment page because it compares both arms. Set user_metrics filters to eligible horizons only within the relevant visuals or measures, not globally. Distinct-day DAU is not summable as unique monthly users. Do not average stored cohort rates.

Validation checklist: unfiltered 5,000 signups, 63.40% activation, 23.89% D7, 10.83% D30, 14.97% course completion, 13.62 paired score gain. Use report CSVs to reconcile. Compare per-cohort values. Show "Synthetic data" in every page. Label fixed global charts. Save locally as FIN8_Product_Analytics.pbix only after manual validation.

No PBIX or Power BI runtime validation is included. The PNG is a Python preview, not a Power BI screenshot.
