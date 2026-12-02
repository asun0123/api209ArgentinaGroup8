# Argentina teacher careers, classroom time and wage bargaining

Code and aggregate evidence supporting Group 8's API-209 / DEV-401 policy memo for Argentinos por la Educación (AxE).

This directory links three questions: how instructional time relates to learning, why wage bargaining can sustain strikes, and how training and career incentives relate to unmet professional-development demand. The policy memo's implementation recommendations are proposals; they are not estimated treatment effects.

## Start here

- [Memo-to-code map](docs/MEMO_CODE_MAP.md): each substantive finding, figure and appendix table mapped to its code and evidence.
- [Data and rebuilding instructions](DATA_SOURCES.md): exact required filenames, locations and environment variables.
- [Methods and interpretation](docs/METHODS_AND_LIMITS.md): weights, samples, validation, denominators and simulation assumptions.
- [Source provenance](docs/source_manifest.json): source-file hashes recorded before portability edits.

### Quick reproduction with committed provincial aggregates

From the GitHub repository root, enter `memo_reproduction` and use Python 3.10 or newer:

```bash
cd memo_reproduction
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python strikes_branch/nash_bargaining/reproduce_memo.py
Rscript scripts/reproduce_descriptives.R
python scripts/validate_submission.py
```

The bargaining runner reproduces historical correlations, the standardized fiscal-volatility regression with HC1 inference, the pooled episode-duration calculation, and the final episode-based scenarios. It reads province-year aggregates included here. The R runner recomputes the national interim-post trend and legal-evidence coverage. It also copies the supplied aggregate PISA appraisal table; that table is regenerated from original PISA files only in the full diagnostics pipeline.

The expected headline checks are:

| Check | Approximate result |
| --- | --- |
| Historical predicted vs. observed provincial strike days, Pearson r | 0.72 |
| Same check after replacing all judgmental strike costs by the median | 0.61 |
| Fiscal-growth volatility, standardized coefficient and HC1 p | 0.530; p = 0.006 |
| Mean relative fiscal growth, HC1 p | 0.294 |
| Provincial strike days per recorded episode, 1983–2014 | 4.25 days |
| Episode-based Pay: Buenos Aires | 13.6 → 8.3 days/year |
| Episode-based Pay: Córdoba | 5.2 → 0.0 days/year |
| Episode-based Pay: Neuquén | 8.2 → 5.9 days/year |
| National interim share of filled public-primary posts | 26.6% in 2011; 38.7% in 2025 |

## Full analysis modules

| Directory | Analysis | Main entry point |
| --- | --- | --- |
| `strikes_branch/analysis` | Aprender 2024 weighted score regressions, school-held-out CV, robustness and wage comparisons | `01_build_dataset.py`, then `02_joint_tests_cv.py` and `03_robustness.py` |
| `strikes_branch/nash_bargaining` | Incomplete-information bargaining game; original calibration; distrust tests; structural estimation; final bonus conversion | `reproduce_memo.py` for final memo outputs; original scripts are retained |
| `Training_Motivation_Logit` | Three separate training-motive logits; the memo uses career points | `run_analysis.R` |
| `Training_Gap_Logit` | Expressed, unmet mathematics-training coverage | `run_analysis.R` |
| `Teacher_Career_System_Diagnostics` | RA post trends and forecasts, PISA appraisal consequences and associations, partial legal review | `run_analysis.R`; `scripts/build_legal_review.py` rebuilds the coded legal review |

Original scripts retain their model definitions and English comments. Portability changes replace one contributor's computer-specific Python paths, make the diagnostics runner accept a project directory, and allow the RA preparation script to initialize a cache from the committed provincial aggregate CSV. The original raw-data rebuilding paths remain available. The final `reproduce_memo.py`, aggregate preparation helper, descriptive runner and submission validator were added to connect the memo to its code.

### Teacher models (base R)

Set the original teacher file before running. Examples for macOS / Linux:

```bash
export TEACHER_DATA='/path/to/Aprender_2023_Docente_6grado_Primaria_Censal.csv'
Rscript Training_Gap_Logit/run_analysis.R Training_Gap_Logit
Rscript Training_Motivation_Logit/run_analysis.R Training_Motivation_Logit
```

Alternatively open the `.Rproj` in each module and source `run_analysis.R` there. Both use base R, survey weights, school-clustered uncertainty and school-grouped validation. Raw teacher records and fitted model objects are not committed. Generated CSVs supplied with the project are retained as aggregate reference outputs and can be overwritten by a full rerun.

### Aprender 2024 score model

```bash
export APRENDER2024_DATA_DIR='/path/to/directory/with/secondary/student/and/principal/CSVs'
python strikes_branch/analysis/01_build_dataset.py
python strikes_branch/analysis/02_joint_tests_cv.py
python strikes_branch/analysis/03_robustness.py
```

The merged Parquet file is generated locally. The principal file must be the **secondary-school** questionnaire. `results_math.txt` records the supplied team run; `02_joint_tests_cv.py` regenerates it. The original `04_nash_model.py`, `05_tables.py` and `06_stability.py` support the exploratory wage and robustness work; the final incomplete-information game lives in `nash_bargaining`. See the data guide for wage inputs.

### Career-system diagnostics

Install R packages `data.table`, `haven`, and `tidyselect` separately. Set `PISA_ROOT` to the original PISA files and run:

```bash
Rscript Teacher_Career_System_Diagnostics/run_analysis.R Teacher_Career_System_Diagnostics
```

The included provincial RA CSV can initialize the RA cache; original PISA files remain required for the full PISA pipeline. Set `RA_ROOT` and `REBUILD_CACHE=1` to rebuild RA aggregates from the annual extracts. Additional RA forecasts and PISA association models are retained for traceability; not all are headline memo claims.

## Evidence boundaries

- The score model uses **Aprender 2024**, not PISA. Classroom-time contrasts and absence coefficients are adjusted associations.
- Historical bargaining fit is **Pearson r**, not R². Calibration and evaluation use the same historical period; the volatility check is auxiliary mechanism evidence, not held-out validation.
- `lev` in `test_distrust.py` is **mean relative revenue growth**, not income or revenue levels. Volatility does not directly measure transparency.
- `Pay` changes the bonus-cost conversion only. `Both` means **Pay + Open**. A funded wage floor and classroom career ladder are not simulated in that table.
- Training motives are multi-select; reporting career points does not mean training solely for points.
- Interim shares count posts, not individual teachers or substitute appointments. PISA appraisal percentages describe student-weighted exposure, not actual individual promotion rates.
- Unresolved legal provisions remain unresolved; they are not coded as verified absences.

## Reproduction status

Before packaging, the two teacher pipelines were rerun against the locally supplied Aprender 2023 source; the aggregate bargaining and descriptive checks were executed; all Python and R scripts were checked for syntax. See `docs/VALIDATION.md` for the actual status. The full student-level 10-fold score analysis and raw PISA/legal-source rebuild are separate, data-dependent workflows; the supplied reference outputs do not imply they were rerun during packaging.

Original Spanish labels and legal quotations are preserved. Analysis code and documentation are in English. Source datasets retain their original providers' terms; this repository does not relicense them or distribute student/teacher microdata.
