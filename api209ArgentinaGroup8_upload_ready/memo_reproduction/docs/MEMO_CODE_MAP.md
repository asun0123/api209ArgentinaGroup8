# Memo-to-code crosswalk

Target: the team's December 2026 memo with technical appendix. Paths below are relative to the memo_reproduction directory.

| Memo location | Work and code | Evidence / output |
| --- | --- | --- |
| II.1; appendix IV.1; Table 3 | `strikes_branch/analysis/01_build_dataset.py`, `02_joint_tests_cv.py`, `03_robustness.py` | `analysis/results_math.txt`: 323,518 students, 10,506 schools; hours slope about 9.66 per category; school-held-out R² 0.1750 → 0.1889 → 0.1894. Categorical absence comparison is in the robustness specification. |
| II.2, II.4; appendix IV.2 | `strikes_branch/nash_bargaining/game_tree.py`, `run_tree.py` | Original PBE solver and historical calibration. Both low-offer nodes share a union response probability. |
| II.2; appendix IV.3 fiscal-volatility regression | `test_distrust.py` T3; final `reproduce_memo.py` | `output/memo_volatility_HC1.csv`: standardized volatility slope about 0.530, HC1 p about 0.006; mean relative growth p about 0.294. |
| II.2; historical fit and common-cost ablation | `reproduce_memo.py` | `output/memo_reproduction_summary.json`: Pearson r about 0.72 and 0.61, not R². |
| II.4; Table 1; appendix Table 4 | `prepare_memo_aggregates.py`, `reproduce_memo.py` | `output/memo_episode_based_scenarios.csv`: pooled duration about 4.25; final Pay 8.3 / 0.0 / 5.9 for BA / Córdoba / Neuquén. |
| Figure 1; appendix IV.5 wage measures | `strikes_branch/analysis/04_nash_model.py` and `05_tables.py` | `analysis/nash_province_panel.csv`, supplied results and table text. CPI-deflated salaries versus national benchmark and 2023–2024 erosion; historical strike colors. |
| II.3; Figure 2(b); appendix IV.4 | `Training_Motivation_Logit/scripts/01_motivation_logit.R`, `model_helpers.R` | `outputs/07_adjusted_probabilities.csv`: career-points probabilities about 35.3%, 44.5%, 46.7%; 23,787 teachers. `04_motivation_overlap.csv` retains coexisting skill motives. |
| II.3; appendix IV.4 unmet demand | `Training_Gap_Logit/scripts/01_training_gap_logit.R` | `outputs/04_adjusted_probabilities.csv`: no-seniority difference about +11.1 pp; 16,273 teachers. Outcome requires both no recent math training and expressed math-training demand. |
| Figure 2(a); appendix IV.5 appointments | `Teacher_Career_System_Diagnostics/scripts/01_ra_prepare.R`; quick `scripts/reproduce_descriptives.R` | `outputs/ra/02_national_post_trends.csv`: interim / (permanent + interim), approximately 26.6% → 38.7%, 2011–2025. |
| Executive summary; appendix Table 5 | Diagnostics `03_pisa_prepare.R`, `04_pisa_models.R` | `outputs/pisa/06_common_sample_evaluation_consequences.csv`: 295-school common sample; salary 11.3%, promotion 25.2%, recognition 47.0% student exposure. |
| Executive summary; statutory benchmarking | Diagnostics `build_legal_review.py`, `05_legal_diagnostics.R` | `data/legal_evidence_ledger.csv`, `outputs/legal/01_24_jurisdiction_matrix.csv`, `02_evidence_coverage.csv`: 24×8 review, 22 documented annual-appraisal clauses; unresolved ≠ absent. |
| III implementation plan; Tables 1–2 | Policy design informed by the above analyses | Wage-floor design, three-tier career ladder, stakeholder positions and 180-day sequencing are recommendations, not additional fitted models. |
| Literature / case evidence | External sources cited by the memo | Long-run earnings effects, Canada/Brazil comparisons and Mendoza's administrative change are not newly estimated by this code. |

## Remaining wording differences in the memo

The repository uses the appendix's technical definitions: Aprender rather than PISA for the score regression; Pearson r rather than R² for bargaining fit; interim posts rather than substitutes for the RA trend; student-weighted exposure rather than individual promotion rates for PISA; and multi-select training motives rather than training solely for points. The final Pay scenario changes the bonus cost only. It does not estimate the effects of a career ladder or a wage floor, and does not establish that attendance penalties always escalate conflict in volatile provinces.
