# Teacher strikes and lost class time in Argentina

Code and data for the strike analysis in our API-209 / DEV-401 final exercise
(Option 1: evidence for a Model Teacher Statute, written for Argentinos por la
Educación). Group 8.

The analysis has two branches. "Branch" here means a line of analysis, not a
git branch. Everything sits in folders on `main`.

| Branch | Question | Status |
|---|---|---|
| Nash | Why do teacher strikes happen, and which statute rules would reduce them? | In the repo |
| Logit | To be added | Not uploaded yet |

## What is in the repo

```
strikes_branch_package/
  analysis/          score regressions (01-03, 05, 06) and the Nash wage check (04)
  nash_bargaining/   the bargaining game: model, inputs, figures, short report
  data/              teacher wages (CGECSE), national CPI (INDEC),
                     strike days 1983-2014 (Jaume & Willén 2019)
```

## Nash branch

### The idea

In each province the teachers' union and the government bargain over the real
wage. If both sides saw the same budget numbers, they would settle without a
strike, because a strike costs both of them. Strikes happen because the union
cannot check the province's claim that "there is no money". The claim may be
true or a bluff, and a strike is how the union tests it.

### Step 1. What the wage data show

File: `analysis/04_nash_model.py`. Results: `analysis/RESULTS_NASH.md`.

Province level, 24 provinces. Wages are the CGECSE gross salary of a primary
teacher with 10 years of seniority, deflated by national CPI. Class suspensions
come from principals' answers in Aprender 2024.

- Provinces with the most suspensions (Neuquén, Santa Cruz, Tierra del Fuego,
  Río Negro) pay 24-66% above the national average and had almost no real wage
  cut in 2024 (between -6% and +6%).
- Provinces with few suspensions took real cuts of 24-42% (San Luis, Santiago
  del Estero, Jujuy, Catamarca, Salta, Entre Ríos).
- Across the 24 provinces, a deeper wage cut goes with fewer suspensions
  (r = -0.47, p = 0.02).

Reading: striking protects wages. This is a pattern in the data, not proof that
strikes cause higher pay.

### Step 2. The bargaining game

Folder: `nash_bargaining/`. Main files: `game_tree.py` (the model) and
`run_tree.py` (runs it for all 24 provinces).

The game has three moves:

1. The province has a good or a bad fiscal year. The government knows which.
   The union only knows the odds.
2. In a bad year the government offers a real wage cut. In a good year it
   either offers the raise it can afford, or pleads poverty and offers the cut.
3. The union sees a low offer and cannot tell which case it is. It accepts or
   strikes. A strike costs teachers pay but reveals the true state.

The model gives four outcomes:

| Outcome | What happens | Example today |
|---|---|---|
| Deterred | Striking costs teachers too much. No strikes, low offers, wages erode. | Mendoza |
| Quiet | Good years are too rare to make a strike worth it. No strikes, wages erode. | San Juan |
| Screening | The government sometimes bluffs. The union sometimes strikes to test it. | Córdoba, CABA |
| Protest | The cut is so deep that striking beats working, even when the union knows the province is broke. | Buenos Aires, Neuquén |

Inputs:

| Input | Source |
|---|---|
| Odds of a good or bad year, size of the raise or cut | Provincial current revenue 2005-2025 (Secretaría de Hacienda, AIF series), measured against national growth |
| Observed strike days per province | Jaume & Willén (2019), mean 2005-14 |
| Real wages and suspensions | CGECSE, INDEC CPI, Aprender 2024 |
| Cost of a strike day to a teacher (docked pay, attendance bonus) | Our own placeholder values. Not yet coded from the statutes. |

Only one number is fitted: strike length, set at 15 days per conflict so the
national average matches the data. Negotiation rounds are fixed at 2 per year.

### Results

**Fit.** Predicted and observed strike days across the 24 provinces, 2005-14:
correlation r = 0.72 (about half of the variation, R² ≈ 0.51), rank correlation
0.69. National mean: 8.8 days predicted, 8.6 observed. If we give every
province the same strike cost and use the fiscal data alone, r = 0.61.

**Where it does not fit.** Predicted strike chance against Aprender 2024
suspensions: r = 0.15.

**Policy tests.** Expected strike days per year, current period:

| Province | Baseline | Full pay docking | 10% attendance bonus | Fiscal transparency |
|---|---|---|---|---|
| Neuquén | 8.2 | 6.7 | 16.7 | 8.2 |
| Buenos Aires | 13.6 | 0 | 0 | 13.6 |
| Córdoba | 5.2 | 0 | 0 | 0 |
| Mendoza | 0 | 0 | 0 | 0 |

![Counterfactual strike days](strikes_branch_package/nash_bargaining/output/fig6_counterfactuals.png)

The same rule does different things in different provinces.

- Attendance penalties remove predicted strikes in Buenos Aires and Córdoba.
  Zero strikes does not mean teachers are better off: in the model wages then
  erode with no conflict.
- In Neuquén, where revenue swings the most, the attendance bonus makes
  strikes more likely (8 to 17 days). The government bluffs more often, so the
  union tests it more often.
- Transparency removes strikes that test a bluff (Córdoba). It does not remove
  strikes against a cut that is real (Buenos Aires, Neuquén). Those need a
  wage floor.

### How to run

```
pip install pandas numpy scipy matplotlib
cd strikes_branch_package/nash_bargaining
python3 run_tree.py
```

This rebuilds `output/results_tree.csv` and figures 4-6 from the committed
`tree_inputs.csv`.

Things to know before running the other scripts:

- `build_tree_inputs.py` needs `serie_aif-apnf-2025.xlsx` (Secretaría de
  Hacienda) placed in `strikes_branch_package/`. That file is not in the repo.
- Scripts in `analysis/` have a folder path written at the top (`DATA`, `OUT`).
  Change it to your own path. They also need `statsmodels`, `patsy`,
  `scikit-learn`, `pyarrow` and `openpyxl`.
- `01_build_dataset.py` and `04_nash_model.py` need the raw Aprender 2024 CSV
  files, which are too large for the repo. The other scripts run from the
  committed `aprender2024_merged.parquet`.
- `run_model.py` is an earlier version of the model with illustrative inputs.
  It produces figures 1-3.

More detail: `nash_bargaining/README.md`, `nash_bargaining/Nash_branch_report.pdf`.

## Score regressions

Also in `analysis/` (scripts 01-03, 05, 06): regressions of Aprender 2024 math
scores on student, school and class-time variables, with joint tests and
10-fold cross-validation. Sample: 323,518 students in 10,506 schools. See
`analysis/RESULTS.md` and `analysis/tables.md`.

## Logit branch

Not uploaded yet. This section will be filled in when the code is in the repo.

## Data sources

- Aprender 2024, secondary census: student and principal files (Ministerio de
  Educación).
- CGECSE teacher salary series: `data/salario_bruto_mg10.xlsx`.
- INDEC national CPI: `data/cpi_nacional.csv`.
- Jaume, D. and Willén, A. (2019), "The Long-Run Effects of Teacher Strikes:
  Evidence from Argentina", *Journal of Labor Economics* 37(4). Replication
  files in `data/jw2019/`.
- Secretaría de Hacienda, AIF provincial revenue series (not in the repo).
