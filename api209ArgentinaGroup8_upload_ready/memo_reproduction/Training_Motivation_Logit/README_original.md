# Training motivations and career incentives

This project examines whether participating public-school teachers report career points, updated teaching methods, and updated subject knowledge as training motivations. It estimates three separate binary Logit models on the same sample, then compares descriptive shares and standardized probabilities.

The project is a first step toward studying alignment between career incentives and motivations. It does not estimate the effect of provincial point rules: a verified statute-coding dataset with historical applicability has not yet been constructed.

## Run in RStudio

1. Open `Training_Motivation_Logit.Rproj`.
2. Open `run_analysis.R` and click Source, or enter `source("run_analysis.R", encoding="UTF-8")` in the Console.
3. Read `outputs/results_interpretation.txt` and inspect the result tables and PNG charts.

Only base R is required. No installation or network access is needed. Keep this project inside Final Project, alongside Aprender and Training_Gap_Logit. The source CSV is read without modification. To override its location, set the TEACHER_DATA environment variable.

Command line: `Rscript run_analysis.R /absolute/path/to/project`.

## Research questions

1. Which participating teachers select increasing career points as a training motivation?
2. How do the associations compare with selecting updated teaching methods or updated subject knowledge?
3. How often do career-point and teaching-related motivations coexist?

These questions concern reported motivations. They do not measure actual teaching effectiveness, strategic behavior, or the causal effect of any statute.

## Outcomes and original wording

All three outcomes are selected=1 and not selected=0, after validity and participation checks. Missing values are not coded as zero.

| Model | Variable | Original Spanish response option |
|---|---|---|
| Career points (primary) | mp14g | Aumentar el puntaje para la carrera docente |
| Teaching methods | mp14a | Recibir actualización en didácticas contemporáneas |
| Subject knowledge | mp14b | Recibir actualización disciplinar |

The authoritative original wording, including accents, is preserved in `reference/official_2023_dictionaries.zip`. The question permits multiple selections. A teacher may have all three motivations; there is no assumption that point seeking and teaching improvement are opposites.

## Primary sample

- Public school: sector=1.
- At least one affirmative training response among mp13a-mp13f, referring to participation in the previous two years.
- Explicit zero on mp14j (the no-training response option).
- At least one selected motivation among mp14a-mp14i.
- Valid responses for all three outcomes, yielding a common model sample.
- Complete core predictors and a positive teacher weight.

The motivation question itself does not explicitly specify a two-year window. Recent training is a sample restriction; the data do not identify the exact training episode behind each motivation. Respondents who select both no training and a substantive motivation are excluded and counted in the response audit. Nonparticipants are not treated as having no career-point motivation. All-zero motivation patterns are not assumed to be valid negative answers.

## Model specification

Each outcome is modeled with employment status, teaching-experience categories, centered age and age squared, hours at this school, other-institution work, teaching credential, rural/urban location, and province fixed effects.

Teacher weights come from ponder and are normalized for model estimation. Quasibinomial with a logit link estimates the same mean-model coefficients as weighted binomial Logit while allowing fractional weights. School-clustered CR1 sandwich standard errors are computed in base R. Full complex-survey stratification and finite-population information are not supplied.

Hours are categorical and are never summed as numeric hours. For other-institution work, codes 1-5 indicate reported work hours, code 6 is not applicable, and missing is a separate category. No student outcomes are linked. Other motivation responses are not used as predictors of the focal motivation.

## Reading the results

- Observed shares directly summarize actual responses, using teacher weights where indicated.
- Adjusted probabilities are model predictions standardized over the common estimation sample. They are not the raw proportion of a group or the prediction for every individual in that group.
- Percentage-point differences compare standardized probabilities with a named reference category.
- Odds ratios compare odds, not probabilities. An OR above one is not a probability increase of the same percentage.
- Confidence intervals reflect school-clustered sampling uncertainty under the model, not all sources of bias.
- Separate models use correlated outcomes from the same people. No formal cross-outcome coefficient equality test is performed; do not infer a significant difference merely because one coefficient is significant and another is not.

## Outputs

| File | Contents |
|---|---|
| 00_sample_flow.csv | Selection stages, records, and schools |
| 01_response_audit.csv | Contradictions and participation-response issues |
| 02_missingness.csv | Missingness among public recent-training participants |
| 03_observed_motivation_prevalence.csv | Actual selection rates for all nine substantive motives |
| 04_motivation_overlap.csv | Joint point and methods/subject-knowledge categories |
| 05_all_logit_coefficients.csv | All three models, including province indicators |
| 06_key_logit_coefficients.csv | Main coefficients, odds ratios, and confidence intervals |
| 07_adjusted_probabilities.csv | Standardized probabilities and differences from reference groups |
| 08_cross_validation.csv | School-grouped five-fold performance, plus a prevalence baseline |
| 09_oof_calibration.csv | Grouped out-of-fold calibration |
| 10_observed_group_rates.csv | Actual rates by employment status, experience, location, and province |
| 11_points_sensitivity_coefficients.csv | Primary-outcome sensitivity specifications |
| 12_sensitivity_samples.csv | Sample sizes and shares for sensitivity specifications |
| motivation_models.rds | Models and school-clustered covariance matrices |
| results_interpretation.txt | Numerical results, interpretation, and limitations |
| sessionInfo.txt | Runtime environment |

Charts distinguish observed shares from adjusted predictions. Motivation-overlap categories are mutually exclusive summaries of three selected options only: selecting points without methods/subject knowledge does not mean selecting points alone.

## Validation and sensitivity

Five folds are assigned by school and reused for all three outcomes. No school appears in both training and validation for a fold. Validation concerns new schools within represented provinces, not future observations or new provinces. AUC measures ranking; Brier score and log loss assess probabilistic prediction. Comparison to the training-fold prevalence baseline indicates whether covariates improve prediction.

Primary-outcome sensitivity analyses include unweighted estimation, broader motivation respondents without the affirmative recent-topic restriction, own-section respondents, and complete other-institution-hours responses. These selections answer somewhat different population questions; they are not interchangeable estimates.

## What is still needed to study statutory alignment

Construct and validate a province-level coding matrix from original statutes and applicable regulations: training-credit rules, credit caps, recognition criteria, promotion weights, and effective dates. Match the rules that applied by the 2023 survey, not later reforms. Start with transparent descriptive comparisons across 24 jurisdictions. A province-invariant rule indicator cannot be estimated together with a complete set of province fixed effects. With only 24 independent rule-setting units, avoid high-dimensional regressions and individual-level pseudo-replication. Any resulting institutional association remains noncausal without a credible design.

## Sources and language

Input: Aprender/2023/Aprender_2023_Docente_6grado_Primaria_Censal.csv. Official dictionaries: https://www.argentina.gob.ar/sites/default/files/2025/11/2023.zip . Random seed: 209402.

Authored output, comments, labels, and narratives are in English. Original Spanish data, variable names, question wording, and codebooks are retained in their original language. Source data are not modified. Interpretation remains conditional on participation and complete answers; no individual teacher ability is assessed.
