# Expressed mathematics-training coverage gap

This project examines which public-school mathematics teachers are more likely to report both no mathematics training in the previous two years and an interest in receiving mathematics training. It identifies contemporaneous support needs and associations, not causal policy effects.

## Language convention

All authored documentation, code comments, tables, charts, and result narratives are in English. Original Spanish source files, variable names, questionnaire wording, and reference materials retain their original language.

## Run in RStudio

1.  Open `Teacher_Training_Gap.Rproj`.
2.  Open `run_analysis.R` and click Source, or run `source("run_analysis.R", encoding="UTF-8")` in the Console.
3.  Read `outputs/results_interpretation.txt`, then inspect the CSV tables and PNG figures.

The project uses base R only; no package installation is required. Keep the project inside Final Project, alongside Aprender. It reads the original teacher CSV without modifying it. Set the TEACHER_DATA environment variable to use an alternative input path.

Command-line usage: `Rscript run_analysis.R /absolute/path/to/project`.

## Sample and variables

- Primary sample: sector=1 (public), mp05b=1 (teaches mathematics), valid mp13c and mp16b, complete core covariates, and a positive weight.
- Outcome: gap=1 if mp13c=2 (no mathematics training in the previous two years) and mp16b=1 (interested in mathematics training). Other valid combinations are zero. Missing outcomes are not coded as zero.
- Predictors: employment status mp06; teaching experience mp04a; age and age squared; hours at this school mp07a; work at other educational institutions mp07b; teaching credential mp08; rural/urban location ambito; and province fixed effects.
- mp07b codes 1-5 indicate reported work hours at other educational institutions; code 6 means not applicable. Missing responses form a separate category and are not treated as no other-school work.
- Training motivations, teaching practices, and other training-demand responses are excluded as predictors to reduce semantic circularity and leakage between related questionnaire outcomes.
- Teacher weights come from ponder. GLM uses normalized weights. Quasibinomial-logit and binomial-logit have the same coefficient estimating equations with the same weights. School-clustered robust standard errors are computed in base R. This is not a complete complex-survey variance estimator with stratification and finite-population corrections.

## Output files

| File | Contents |
|----|----|
| 00_sample_flow.csv | Records, schools, and valid outcomes at each selection stage |
| 01_missingness.csv | Variable missingness among public mathematics teachers |
| 02_logit_all_coefficients.csv | All coefficients, school-clustered standard errors, odds ratios, and 95% intervals |
| 03_logit_key_coefficients.csv | Main results excluding province indicators |
| 04_adjusted_probabilities.csv | Standardized probabilities and percentage-point differences from reference categories |
| 05_group_descriptives.csv | Raw and weighted gap prevalence by group in the estimation sample |
| 06_cross_validation.csv | School-grouped five-fold AUC, Brier score, and log loss, including a baseline |
| 07_oof_calibration.csv | Binned out-of-fold calibration |
| 08_sensitivity_coefficients.csv | Unweighted, all-public-teacher, own-section-respondent, and observed-other-school-hours sensitivity specifications |
| 09_sensitivity_samples.csv | Sample sizes for sensitivity specifications |
| logit_model.rds | Main model and school-clustered covariance; load with readRDS |
| results_summary.txt | Numerical results and methodological limitations |
| results_interpretation.txt | Plain-language interpretation of the findings |
| sessionInfo.txt | R version and session information |

An odds ratio above one indicates higher adjusted odds, not a probability increase of the same proportion. For policy audiences, prioritize the adjusted probabilities and percentage-point differences in table 04. Compare directions and intervals across sensitivity specifications rather than selecting only significant results.

Five-fold validation groups observations by school, with preprocessing rules fixed in advance. No validation school appears in its corresponding training set. It evaluates new schools in represented provinces, not new provinces or future years. Excluding incomplete core covariates can introduce selection bias; inspect sample flow and missingness.

## Sources and reproducibility

- Original data: Aprender/2023/Aprender_2023_Docente_6grado_Primaria_Censal.csv.
- Official codebooks: <https://www.argentina.gob.ar/sites/default/files/2025/11/2023.zip> . A copy is retained under reference/ in the original Spanish.
- Random seed: 209401. The execution environment is recorded in outputs/sessionInfo.txt.
- The local teacher and student files currently have no overlapping school IDs. Student outcomes are not linked, and this analysis cannot estimate training effects on student achievement.

Policy recommendations require complementary coding of the 24 jurisdictions' statutes, relevant research, and political and administrative feasibility analysis. This project does not evaluate individual teachers' ability.
