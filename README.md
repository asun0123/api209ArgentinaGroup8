# Teacher careers, class time and strikes in Argentina

Code and data behind Group 8's policy memo for Argentinos por la Educación
(AxE). API-209 / DEV-401 final exercise, Option 1 (Argentina), December 2026.

Team: Chenglin Gao, Chenglin Gong, Fuzhi Huang, Qianyi Sun, Kelly Xu, Yuwen Zhao.

The memo asks three questions:

1. How much does lost class time matter for student learning?
2. Why do teacher strikes keep happening, and which rules would reduce them?
3. Do training and career rules reward what helps teaching?

## What is in the repo

```
README.md                                 this file
Dev401_Api209_FinalAssignment*.pdf        the memo
api209ArgentinaGroup8_upload_ready/
  memo_reproduction/                      FINAL CODE. Start here.
    strikes_branch/analysis/              test-score regressions (Python)
    strikes_branch/nash_bargaining/       strike bargaining model (Python)
    Training_Motivation_Logit/            why teachers train (R)
    Training_Gap_Logit/                   who needs training and does not get it (R)
    Teacher_Career_System_Diagnostics/    posts, appraisal, statute review (R)
    docs/                                 memo-to-code map, methods, validation
    DATA_SOURCES.md                       where to get the raw data
strikes_branch_package/                   first version of the strike work, kept as uploaded
```

Use `memo_reproduction/` for anything in the memo. `strikes_branch_package/`
is the earlier strike package. It is kept for the record, with its figures and
short report. Its scripts have one team member's folder paths written in them,
and its policy numbers were later updated (see "Two versions of the strike
scenarios" below).

## Findings and where the code is

All paths below start from
`api209ArgentinaGroup8_upload_ready/memo_reproduction/`.

| Memo section | Finding | Data | Code |
|---|---|---|---|
| II.1 | Schools with 7+ daily class hours score about 39 points higher in math than schools with 3 or fewer. Where principals call teacher absence a grave problem, scores are about 7 points lower. | Aprender 2024, 323,518 students in 10,506 schools | `strikes_branch/analysis/` scripts 01-03 |
| II.1 | Class-time variables improve out-of-sample fit (R² 0.175 to 0.189). Adding resources and climate adds almost nothing more (0.189). | Same | `02_joint_tests_cv.py` |
| II.2 | The bargaining model's predicted strike days line up with observed strike days across 24 provinces, 2005-14: correlation r = 0.72. With the same strike cost for every province, r = 0.61. | Provincial revenue (Secretaría de Hacienda), strike days (Jaume and Willén 2019) | `strikes_branch/nash_bargaining/reproduce_memo.py` |
| II.2 | Strikes are more common where provincial revenue swings more (standardized slope 0.53, p = 0.006). Average revenue growth is not significant (p = 0.29). | Same | Same |
| II.2, Fig. 1 | High-strike provinces pay 24-66% above the national average. Low-strike provinces took real wage cuts of 20-42% in 2024. | CGECSE salaries, INDEC CPI | `strikes_branch/analysis/04_nash_model.py` |
| II.3, Fig. 2b | Chance of naming career points as a reason to train: 35% for permanent teachers, 44% for interim, 47% for substitutes. | Aprender 2023 teachers, 23,787 teachers | `Training_Motivation_Logit/` |
| II.3 | Teachers with no seniority are 11 percentage points more likely to want math training and not get it. | Aprender 2023 teachers, 16,273 teachers | `Training_Gap_Logit/` |
| II.3, Fig. 2a | Interim posts rose from 26.6% of filled public primary posts in 2011 to 38.7% in 2025. | Relevamiento Anual 2011-2025 | `Teacher_Career_System_Diagnostics/` |
| Exec. summary | Appraisal affects promotion for 25% of students in public schools, salary for 11%, public recognition for 47%. | PISA 2022, 295 public schools | `Teacher_Career_System_Diagnostics/` |
| Exec. summary | 22 of 24 jurisdictions have an annual appraisal clause in the texts we reviewed. Only 1 has a documented classroom career path. | Provincial teacher statutes | `Teacher_Career_System_Diagnostics/` |

Strike scenarios (memo Table 1), expected strike days per year:

| Province | Today | Attendance bonus ("Pay") | Open accounts ("Open") | Both |
|---|---|---|---|---|
| Buenos Aires | 13.6 | 8.3 | 13.6 | 0 |
| Córdoba | 5.2 | 0 | 0 | 0 |
| Neuquén | 8.2 | 5.9 | 8.2 | 0 |

- "Pay": teachers lose a 10% monthly attendance bonus when they strike.
- "Open": the province's budget can be checked by the union, so the
  government cannot bluff about having no money.

A full list, finding by finding, is in
[`docs/MEMO_CODE_MAP.md`](api209ArgentinaGroup8_upload_ready/memo_reproduction/docs/MEMO_CODE_MAP.md).

## Quick check (no raw data needed)

This reruns the strike model, the revenue regression, the scenario table and
the interim-post trend from small province-level files in the repo. It takes
a few seconds.

Needs Python 3.10+ with `numpy` and `pandas`, and R (base R only).

```bash
cd api209ArgentinaGroup8_upload_ready/memo_reproduction
python -m pip install -r requirements.txt
python strikes_branch/nash_bargaining/reproduce_memo.py
Rscript scripts/reproduce_descriptives.R
python scripts/validate_submission.py
```

What you should see:

| Check | Result |
|---|---|
| Predicted vs. observed strike days, r | 0.72 |
| Same, with one strike cost for all provinces | 0.61 |
| Revenue swings: slope and p-value | 0.53, p = 0.006 |
| Strike days per strike episode, 1983-2014 | 4.25 |
| Interim share of posts | 26.6% (2011), 38.7% (2025) |
| `validate_submission.py` | `"status": "passed"` |

## Full rerun (raw data needed)

Student and teacher records are not in `memo_reproduction/`. To rerun the
models from the start, download the files below and set the paths as described
in [`DATA_SOURCES.md`](api209ArgentinaGroup8_upload_ready/memo_reproduction/DATA_SOURCES.md).

| Analysis | Raw data you need | Run |
|---|---|---|
| Test-score regressions | Aprender 2024 secondary student and principal files | `strikes_branch/analysis/01_build_dataset.py`, then `02_joint_tests_cv.py`, `03_robustness.py` |
| Training logits | Aprender 2023 teacher file (6th grade primary) | `Rscript Training_Motivation_Logit/run_analysis.R Training_Motivation_Logit` and the same for `Training_Gap_Logit` |
| Posts, appraisal, statutes | Relevamiento Anual 2011-2025, PISA 2022, statute texts | `Rscript Teacher_Career_System_Diagnostics/run_analysis.R Teacher_Career_System_Diagnostics` |
| Strike model inputs | Secretaría de Hacienda revenue workbook, Jaume-Willén replication files | `strikes_branch/nash_bargaining/prepare_memo_aggregates.py` |

The diagnostics module also needs the R packages `data.table`, `haven` and
`tidyselect`. The two logit modules use base R only.

What was rerun before upload and what was not is listed in
[`docs/VALIDATION.md`](api209ArgentinaGroup8_upload_ready/memo_reproduction/docs/VALIDATION.md).

## How to read the results

- **These are associations, not causal effects.** The score gaps, the logit
  results and the wage pattern show what goes together in the data.
- **Test scores are from Aprender 2024**, the national assessment. PISA 2022
  is used only for the appraisal results.
- **The strike model fit is a correlation (r), not R².** r = 0.72 means the
  model explains about half of the variation across provinces. The model is
  fitted and checked on the same years, so this is not an out-of-sample test.
- **Strike costs are our own placeholder values.** They are not yet coded
  from each province's statute.
- **The scenario table is a model simulation.** It does not estimate the
  effect of a wage floor or a career ladder.
- **Interim share counts posts, not people.** It is interim posts divided by
  permanent plus interim posts. Substitute appointments are not included.
- **PISA shares are weighted by students.** They show the share of students
  in schools where the principal reports the link, not the share of teachers
  promoted.
- **Training reasons can overlap.** A teacher who names career points may
  also name better teaching.
- **The statute review is partial.** A rule we did not find is marked
  "unresolved", not "absent".

More detail:
[`docs/METHODS_AND_LIMITS.md`](api209ArgentinaGroup8_upload_ready/memo_reproduction/docs/METHODS_AND_LIMITS.md).

## Two versions of the strike scenarios

The first strike package (`strikes_branch_package/`) charged the lost
attendance bonus on every strike day. Under that rule the bonus made strikes
in Neuquén more likely (8.2 to 16.7 days). The final version in
`memo_reproduction/` charges the bonus once per strike episode, using the
historical average of 4.25 strike days per episode. Under that rule Neuquén
falls to 5.9 days. The memo uses the final version. Figures 1-6 and
`Nash_branch_report.pdf` in `strikes_branch_package/` show the first version.

## Data sources

- Aprender 2024 (secondary students and principals) and Aprender 2023
  (primary teachers), Ministerio de Educación.
- Relevamiento Anual 2011-2025, Ministerio de Educación.
- PISA 2022 student and school questionnaires, OECD.
- CGECSE teacher salary series (primary teacher, 10 years of seniority).
- INDEC national consumer price index.
- Secretaría de Hacienda, provincial current revenue series.
- Jaume, D. and Willén, A. (2019), "The Long-Run Effects of Teacher Strikes:
  Evidence from Argentina", *Journal of Labor Economics* 37(4), replication
  files.
- Provincial teacher statutes (legal texts).

Each dataset keeps its provider's terms of use.
