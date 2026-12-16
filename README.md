# FIN 8 | Financial Learning Product Analytics

**Tracy Doan · Independent portfolio extension · Synthetic data**

FIN 8 originated as a 2022 MSc Data Science team prototype at the University of the West of England, involving financial-literacy research, questionnaires, Agile planning and prototype testing. This separate portfolio exercise explores how a financial-learning product could be measured after launch. It does not represent a deployed application, real user outcomes, or an extension of the original team deliverables. The original [MSc repository](https://github.com/thodoan0208/Financial-Literacy-Application) remains separate.

**Status:** reproducible synthetic analytics prototype; Python/SQLite checks passed locally. Power BI implementation is a design specification, not a delivered PBIX.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-SQLite-224B70?logo=sqlite&logoColor=white) ![Analytics](https://img.shields.io/badge/Product%20Analytics-Experimentation-168469) ![Tests](https://img.shields.io/badge/Local%20tests-20%2F20-168469) ![Data](https://img.shields.io/badge/Data-Synthetic-54758D)

| Synthetic learners | Learning events | Activation D0–D6 | D7 retention |
|:---:|:---:|:---:|:---:|
| **5,000** | **32,889** | **63.40%** | **23.89%** |

![FIN 8 analytical preview](assets/dashboard_preview.png)

*All metrics are generated from synthetic data; this is a Python-generated preview, not a deployed dashboard or real product outcome.*

**Explore:** [Warehouse & data quality](notebooks/01_data_warehouse_quality.ipynb) · [Funnel & retention](notebooks/02_product_funnel_retention.ipynb) · [Experimentation & segmentation](notebooks/03_experiment_quiz_segmentation.ipynb) · [Test evidence](reports/test_log.txt) · [Vietnamese guide](docs/HUONG_DAN_VI.md)

## 01 · Business problem
Where do learners disengage, how can onboarding be improved, and how can progress and learning behavior be measured? The simulated product team needs trustworthy KPIs, an experiment decision and actionable learner segments.

## 02 · Scope and data
5,000 fictional learners, 32,889 learning events, 5,331 quiz records, 4 courses (4 lessons each), 5,000 experiment assignments; June–November 2026. Seed 42; cutoff 2026-11-30. All CSV files are generated, not collected from actual learners or employers.

## 03 · Architecture
```mermaid
flowchart LR
 A[Seeded Python generator] --> B[Raw CSV]
 B --> C[SQLite relational warehouse]
 C --> D[SQL KPI marts]
 D --> E[Python statistical analysis]
 E --> F[Reports and dashboard preview]
 D --> G[Power BI specification]
 C --> H[Data quality tests]
 D --> H
```

[Data dictionary](docs/DATA_DICTIONARY.md) · [KPI definitions](docs/KPI_CONTRACT.md)

## 04 · Data quality
Primary and foreign keys, dates, event order, quiz bounds, assignment consistency, cohort denominators, independent reconciliation. See [test evidence](reports/test_log.txt).

## 05 · Analysis methodology
- Fixed-window activation, exact-day retention and a mature-user 30-day learning funnel.
- Cohort, channel and course comparisons.
- Simulated randomized onboarding A/B experiment: intent-to-treat within mature users, two-proportion z test, unpooled Wald confidence interval, sample ratio mismatch check.
- Matched pre/post quiz analysis (selected completers; not causal).
- StandardScaler + K-means on first-seven-day activity features; select K from 2–5 using silhouette. Descriptive, not prediction.

## 06 · Results on generated data
| KPI | Value |
|---|---:|
| Activation D0–D6 | 63.40% (3,054 / 4,817) |
| Exact D1 retention | 39.96% |
| Exact D7 retention | 23.89% |
| Exact D30 retention | 10.83% |
| 30-day lesson completion | 90.22% |
| 30-day course completion (starters) | 14.97% |
| Mean matched quiz gain | 13.62 points (2,206 pairs) |

Simulated onboarding activation: control 58.62%, treatment 68.19%, +9.57 percentage points (95% CI +6.86 to +12.27 pp). The generator intentionally encodes treatment effects; this is a demonstration of analysis, not evidence of actual impact. D7 guardrail is exploratory. The highest tested silhouette was K=5 (0.741).

## 07 · Dashboard and visualization
[Power BI design](powerbi/DASHBOARD_SPEC.md) · [DAX measure specification](powerbi/measures.dax)

## 08 · Recommendations
- Test onboarding prompts in a real controlled experiment with a pre-registered hypothesis and sample size; monitor guardrails.
- Investigate drop-off between signup and first lesson, and between first completion and full course completion.
- Use early engagement tiers to design candidate nudges, not to assert causal impact.
- Evaluate real learning gains with a representative assessment protocol and missing-data analysis before drawing conclusions.

## 09 · Limitations
Synthetic behavior and outcomes by construction; simulated assignment and quiz gain are not real-world evidence. Date granularity, no session duration, no revenue, no production instrumentation or user research beyond the historical academic context. No prediction model or production deployment. Quiz gain is selected on matched completers. The clusters are exploratory, may reflect discrete activity counts, and require validation against alternatives. Power BI DAX and visuals are specifications not runtime-tested in Power BI.

## 10 · Reproduce
Tested locally using Python 3.12.16; dependency versions in requirements.txt. From the repository root:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.generate
python -m src.pipeline
python -m unittest discover -v
python -m src.analyze
python -m src.build_notebooks
```

The three notebooks include locally executed Python outputs (not a hosted Jupyter/Colab run). See [Vietnamese setup and GitHub guide](docs/HUONG_DAN_VI.md).

| Path | Contents |
|---|---|
| data/raw, data/processed | Generated source data, reusable KPI marts |
| sql | SQLite schema, analytical views |
| src | Generator, ETL, analysis, notebook builder |
| notebooks | Three guided analytical notebooks |
| tests | Data quality tests |
| reports | KPI, experiment, segmentation and test evidence |
| powerbi | Dashboard and DAX specifications |
| docs | Metric contract, data dictionary, Vietnamese guide |

| assets | Python-generated dashboard preview |
