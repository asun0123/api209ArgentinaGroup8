# Joint hypothesis testing: what moves Aprender 2024 math scores?

**Branch:** joint hypothesis testing + k-fold CV (API-209 Final Exercise, Option 1 Argentina).
**Data:** Aprender 2024 secondary census (final-year students) merged with the principal
(directivos) questionnaire by school ID. Estimation sample: **323,518 students in 10,506
schools** (89.6% of merged records). Outcome: math scaled score `mpuntaje`
(mean 471, SD 73). WLS with Aprender math weights (`ponderM`), SEs clustered by school.

## Variable blocks

| Block | Variables (source) |
|---|---|
| SES | NSE index, mother's education (student file) |
| Student | sex, repeated grade, overage, migrant, has child, own absences (ap27) |
| Structure | private sector, urban, 24 province fixed effects |
| **Teacher time** | **teacher absenteeism (dp32f), teacher lateness (dp32g), class suspensions (dp32h), daily instruction hours (dp31)** |
| Resources | infrastructure (dp32l), materials (dp32m), teacher-training deficit (dp32n) |
| Climate | student conflicts (dp32i), teacher–student ties (dp32j), school–family ties (dp32k) |

dp32 items: principal rates each as 1 "not a problem" … 4 "grave problem" (Q32 of the
directivos questionnaire). dp31: daily hours the tested students attend (1 = ≤3h … 5 = ≥7h).

## Joint F-tests (cluster-robust, full model, R² = 0.19)

| Block | k | F | p |
|---|---|---|---|
| SES | 7 | 531.0 | <1e-300 |
| Student | 11 | 537.4 | <1e-300 |
| Structure (sector, urban, province FE) | 25 | 51.9 | 7e-243 |
| **Teacher time** | 4 | **159.2** | 2e-132 |
| Resources | 3 | 10.5 | 7e-07 |
| Climate | 3 | 5.0 | 0.002 |
| Absenteeism + lateness + suspensions only | 3 | 8.3 | 2e-05 |

Every block clears conventional significance — with n=323k that is expected; the useful
ranking comes from effect sizes and cross-validation below.

## Key coefficients (score points)

- **Daily instruction hours (dp31): +9.7 per category** — by far the largest school-side
  lever; ≤3h vs ≥7h ≈ 39 points ≈ 0.53 SD.
- **Teacher absenteeism (dp32f): −2.2 per severity step**; dummy coding shows a monotonic
  dose-response: minor −1.3 (ns), moderate −3.8, grave −7.0 (≈0.10 SD) vs "not a problem".
- Lack of teaching materials (dp32m): −2.1 per step.
- Private sector: +17.9; female: −16.6 (math); NSE index: +1.45/point (≈ +37 points
  across its range); repeated grade: −7.5.
- Class suspensions (dp32h) flips positive (+2.0) conditional on absenteeism and
  lateness — collinearity within the block; interpret the block jointly, not item by item.

Language scores (lpuntaje, ponderL): same pattern (absenteeism −2.5, hours +9.2).

## 10-fold cross-validation (folds grouped by school, weighted)

| Model | k | CV RMSE | CV R² |
|---|---|---|---|
| M1 SES only | 7 | 68.52 | 0.110 |
| M2 + student | 18 | 67.26 | 0.142 |
| M3 + structure | 43 | 65.97 | 0.175 |
| **M4 + teacher time** | 47 | **65.41** | **0.189** |
| M5 full (+resources, climate) | 53 | 65.39 | 0.189 |
| M5 minus teacher time | 49 | 65.94 | 0.176 |

Take-aways:
1. No overfitting: CV R² ≈ in-sample R² at every step (school-grouped folds are the
   honest test, since school-level predictors repeat within schools).
2. **The teacher-time block adds ~1.4pp of out-of-sample R² on top of everything else —
   more than resources and climate combined (+0.05pp).** Dropping it from the full model
   costs the most predictive power of any school-side block.
3. Consistent with Memo 2: lost class time (hours + teacher absence) is the binding
   school-side constraint on learning.

## Limitations

- Associational only: statutes/absenteeism are not randomly assigned; principal reports
  are perceptions, not audited absence rates.
- dp32 is school-level; within-school student variation is absorbed by SES/student blocks.
- 10.4% of merged students drop from complete-case estimation; 6% of schools lack a
  usable principal questionnaire (non-response likely non-random, plausibly weaker schools).
- R² of 0.19 is normal for student-level score regressions; most variance is individual.

## Files

- `01_build_dataset.py` — download/merge (data in `../data/`, from AxE Drive folders)
- `02_joint_tests_cv.py` — main joint tests + CV (`results_math.txt`)
- `03_robustness.py` — language outcome, dummy-coded absenteeism
