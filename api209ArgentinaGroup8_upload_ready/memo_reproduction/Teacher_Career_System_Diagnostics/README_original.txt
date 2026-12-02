TEACHER CAREER SYSTEM DIAGNOSTICS

Open Teacher_Career_System_Diagnostics.Rproj and run source("run_analysis.R").
Requires R packages data.table, haven and tidyselect. No package installation
or network call occurs in the analysis. Cached RA and PISA aggregates make
routine runs independent of earlier model projects and the raw-data location.

For raw-data rebuilding, set RA_ROOT and PISA_ROOT (default ../RA and ../PISA)
and REBUILD_CACHE=1. To rebuild the partial legal review, run the Python script
scripts/build_legal_review.py with LEGAL_REVIEW_ROOT and STATUTES_ROOT pointing
to the sibling Statute_Motivation_2023 and Teaching Statutes folders.

RA MODELS
Population: public primary functional teaching posts, including management,
classroom, support and sole-teacher posts, in the supplied 2011–2025 extracts.
Interim share = interim / (permanent + interim).
Vacancy share = unfilled / (permanent + interim + unfilled).
These are posts, not distinct teachers. Substitute/replacement counts overlap
underlying permanent/interim positions and are therefore not added to either
denominator. Hours, modules and outside-functional-establishment posts are
excluded. Snapshot vacancies do not measure annual unstaffed days.
Primary results pool all primary teaching-post categories. Role inventories
are descriptive and cannot identify actual promotions or classroom career ranks.

Models are fractional logits, not binary individual-outcome logits. The models
use lagged shares, post totals, rural composition, management/support composition,
time and province indicators. Persistence and a smaller autoregression are
explicit comparators. Expanding-window tests forecast 2021–2025 using only earlier
years. Validation weights are lagged funded posts known at the forecast origin.
Equal-province metrics are also reported. More complex models may perform worse.
2026 output is a one-year-ahead projection from the supplied 2025 extract. It is
not observed 2026 data, a verified present-year estimate, or a causal reform scenario.
Coefficient SEs are CR1 clustered by 24 provinces, with t(23) intervals. They
describe model uncertainty, not sampling variance from this administrative census.

The 2020 extract contains UTF-8 mojibake. Reversible Latin-1/Windows-1252 byte
recovery is applied to affected values, preserving accents and logging repaired
cell counts. Original source files are unchanged. School IDs are not assumed
stable across years. Province/year labels define the longitudinal units.

PISA MODELS
Separate school-level logits predict principal-reported moderate/large evaluation
impact on (1) promotion opportunities and (2) public recognition. These are not
actual individual promotions or verified rewards. Predictors are feedback,
mentoring, mathematics workshops, school ESCS, community size and log school size.
No other item from the evaluation-consequence battery is used as a predictor.
Student-exposure weights sum pupil W_FSTUWT within school. All 80 supplied Fay-BRR
replicates are used, with Fay factor 0.5 and recomputed school ESCS. Approximate
normal 95% intervals include sampling-design uncertainty, not confounding.
Ten repeated five-fold school validations compare prevalence, context and full
models. They assess other schools, not future years. AUC=0.5 is the chance
reference, even if pooled fold-prevalence predictions have AUC below 0.5.
The seven evaluation consequences are also summarized on a common response sample.

LEGAL REVIEW
The 24-by-eight matrix covers all four assignment dimensions, but the review
remains incomplete. Documented_in_reviewed_text means a literal clause was
found in the supplied document and is traceable to a Spanish excerpt and page.
Unresolved means not established, not no provision. Full 2022/2023 amendment
chains are not verified. Branch-specific examples are flagged in the ledger.
National-statute-derived texts are not independent provincial rule observations.
The matrix measures evidence availability; it is not a ranking of legal quality.
Official CABA Law 6544/2022 corroborates the existence of a classroom-career
provision. Its existence does not prove implementation or universality.
No regression assigns a zero to an unverified rule or estimates its causal effect.

Outputs are numeric tables, fitted R objects, validation checks and bar charts.
Interpretation and policy recommendations are supplied in the chat, not a report.
