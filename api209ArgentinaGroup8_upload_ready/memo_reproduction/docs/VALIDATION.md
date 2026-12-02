# Validation before publication

Validation date: 2026-12-02. Text files use LF line endings; original Spanish text and numeric values are preserved.

## Executed successfully

- `Training_Gap_Logit/run_analysis.R` on the supplied Aprender 2023 teacher CSV: complete pipeline, including school-grouped validation, adjusted probabilities and sensitivity analyses. Main sample: 16,273 teachers in 12,288 schools; no-seniority gap difference approximately +11.1 percentage points.
- `Training_Motivation_Logit/run_analysis.R` on the same supplied teacher CSV: complete three-outcome pipeline, including school-grouped validation and sensitivity analyses. Common sample: 23,787 teachers; career-points adjusted probabilities approximately 35.3%, 44.5%, 46.7%.
- `strikes_branch/nash_bargaining/reproduce_memo.py`: historical fit and common-cost ablation, standardized T3 volatility regression with HC1 inference, pooled episode-duration calculation and final episode-based scenarios. Province-level snapshots were rebuilt from the supplied raw fiscal and provincial strike files.
- `scripts/reproduce_descriptives.R`: national interim-post trend recomputed from 360 provincial aggregates; 24×8 legal coding summarized. The aggregate PISA reference table was read and its denominator checked.
- `scripts/validate_submission.py`: Python syntax and memo-facing sample, probability, scenario, legal and PISA invariants.
- `scripts/check_r_syntax.R`: all 16 R source files parsed successfully.

The local validation environment used Python 3.12 with numpy/pandas and R 4.4.1. The full Python dependency ranges in `requirements.txt` are for rebuilding the original teammate analyses; they are not a frozen, fully reinstalled environment.

## Reference outputs retained; not fully rerun during packaging

- The 323,518-student Aprender 2024 tenfold score analysis. Its supplied `results_math.txt` was checked against the memo's sample and CV table. The portable source scripts are included for a fresh raw-data run.
- Full raw PISA preparation, 80-replicate estimation and repeated validation. The common-sample consequence output is included and checked; no school-level PISA cache is published.
- RA rolling forecasts and raw annual import; underlying provincial aggregate identities and headline national shares were checked. Optional role-count rebuilding needs annual source extracts.
- The original T1/T2 distrust tests and structural MLE/bootstrap. T3 is independently reproduced in the quick runner with equivalent OLS/HC1 equations.
- Re-extraction of every legal PDF or verification of complete survey-date amendment chains. The coded review and provenance ledger are included, with unresolved entries preserved.

A successful data check does not establish causality, policy effectiveness, complete legal coverage or future predictive accuracy. Literature and case-study claims remain external evidence.
