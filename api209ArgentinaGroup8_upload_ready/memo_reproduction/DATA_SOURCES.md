# Data sources and paths

## Included aggregate material

The repository contains small, province-level inputs and aggregate result tables. It does not contain student/teacher microdata, school-level PISA caches, the full legal PDFs, or trained R objects.

- `strikes_branch/nash_bargaining/tree_inputs.csv` and `province_inputs.csv`: supplied provincial fiscal-state summaries and judgmental strike-cost flags. These flags are placeholders, not a harmonized historical statute dataset.
- `strikes_branch/nash_bargaining/data/volatility_province_year_inputs.csv`: 216 provincial fiscal/strike observations for 2006–2014, rebuilt with the supplied `estimate_structural.py::build_panel`. Fiscal growth is relative to consolidated national growth and clipped to [-0.5, 0.5].
- `strikes_branch/nash_bargaining/data/strike_episode_province_year_inputs.csv`: 768 province-year episode/day observations for 1983–2014, excluding national strikes. The pooled ratio is approximately 4.25 days per episode. It is not the mean of province-year ratios.
- `Teacher_Career_System_Diagnostics/data/ra_province_primary_panel.csv`: 360 provincial public-primary post aggregates, 2011–2025. Original labels are Spanish.
- Legal coding dictionaries, source hashes and Spanish evidence excerpts: an explicitly partial review of the supplied legal corpus. No unverified absence is coded zero.
- Module `outputs/` CSV files and the teammate's `results_math.txt`: reference aggregate estimates and validation summaries. Files copied from prior runs are not evidence of a new full-data rerun.

The source-file inventory is in `docs/source_manifest.json`. After portability edits, the final-package inventory and hashes are in `docs/package_manifest.json`.

## Aprender 2023 teachers

Provider: Argentina's national educational evaluation program, Aprender. Required supplied filename:

`Aprender_2023_Docente_6grado_Primaria_Censal.csv`

Export its absolute path as `TEACHER_DATA`. The two teacher projects also retain the original relative fallback `../Aprender/2023/`. Files use semicolon separators and the supplied coding dictionaries. Neither model pools teachers across different surveys.

## Aprender 2024 secondary students and principals

Set `APRENDER2024_DATA_DIR` to a directory containing:

- `Aprender_2024_Estudiantes_5_6grado_Secundaria_Censal.csv`
- `Aprender_2024_Directivos_Secundaria_Censal.csv`

Use the secondary principal questionnaire, not the primary-school sample. `01_build_dataset.py` makes the merged Parquet locally. `02_joint_tests_cv.py` uses mathematics weights and school-grouped tenfold CV. `03_robustness.py` separately estimates categorical absence comparisons.

For the wage-comparison code `analysis/04_nash_model.py`, that same data directory must additionally contain `salario_bruto_mg10.xlsx` and `cpi_nacional.csv`. The salary sheet is the supplied CGECSE gross primary-teacher salary series at ten years of seniority; CPI is the supplied national series. The CPI aggregate is included under `strikes_branch/data/`.

## Bargaining inputs and distrust tests from raw sources

Place `serie_aif-apnf-2025.xlsx` at `strikes_branch/serie_aif-apnf-2025.xlsx`. It is the supplied provincial fiscal workbook (current revenues, Secretaría de Hacienda). Place the following supplied Jaume–Willén replication files under `strikes_branch/data/jw2019/`:

- `Day_lost_by_year_1983_2014_no_national_strikes.dta`
- `number_teacher_strikes_1983_2014_no_national_strikes.dta`
- `Teacher_wages_and_strikes.dta`

The Jaume–Willén (2019) paper and replication materials are the source of the strike records; these are external datasets, not new estimates of long-run earnings effects by this project.

To rebuild the snapshots and run the original mechanism tests:

```bash
python strikes_branch/nash_bargaining/prepare_memo_aggregates.py
python strikes_branch/nash_bargaining/test_distrust.py
```

T1 and T2 in `test_distrust.py` additionally need the source wage panel. T3 uses `build_panel` and its fiscal inputs. The quick `reproduce_memo.py` independently reproduces T3 from the included aggregate panel using equivalent OLS/HC1 calculations. Structural MLE and its 200 bootstraps are an optional, more expensive extension and are not needed to reproduce the memo's headline scenario table.

## Relevamiento Anual, 2011–2025

`RA_ROOT` points to annual extract directories `2011/` through `2025/`. `01_ra_prepare.R` selects the supplied filenames ending in `CargosBis.csv` or `Base 4Bis- Cargos.csv`, and requires the original Spanish fields listed in the code. The aggregate CSV included here suffices for the memo's national interim-post trend. Rebuilding role-level counts from scratch requires the annual extracts.

Official series context: https://www.argentina.gob.ar/educacion/evaluacion-e-informacion-educativa/relevamiento-anual-ra

## PISA 2022

Set `PISA_ROOT` to the supplied directory. The code expects:

- `cy08msp_stu_qqq-020.dta` at the root;
- exactly one `CY08MSP_SCH_QQQ.dta` anywhere beneath that root.

These are the supplied OECD PISA student and school questionnaires. The code keeps Argentina, creates student-exposure weights, and uses the supplied 80 Fay-BRR replicates. The memo's common appraisal sample has 295 public schools. The committed appraisal-consequence CSV is a reference summary; to reproduce it from records, run the full diagnostics pipeline with these files.

## Provincial legal texts

The coded legal CSVs can be summarized without the PDFs. To rebuild the review itself, set `STATUTES_ROOT` to the supplied legal PDFs and `LEGAL_REVIEW_ROOT` to the earlier source inventory/text directory. It must contain `evidence/local_source_inventory.csv` and `evidence/text/Sxxx.json` files matching the source hashes. Run:

```bash
python Teacher_Career_System_Diagnostics/scripts/build_legal_review.py
```

This verifies selections from a supplied corpus, not complete survey-year amendment chains. `reference_sources.csv` and `legal_source_manifest.csv` identify sources, including the official CABA classroom-career precedent. Source documents and original datasets retain their providers' terms.
