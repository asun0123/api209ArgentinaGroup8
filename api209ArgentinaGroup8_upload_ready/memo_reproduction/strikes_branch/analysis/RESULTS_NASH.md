# Nash bargaining model of teacher absenteeism (experimental branch)

**Setup.** In each province, the teachers' union and the provincial government bargain over the real wage; the generalized Nash solution is `w* = r + β_p (F_p − r)` with `β_p` union bargaining power, `F_p` fiscal capacity, `r` the labor-market outside option. A teacher's **main option** is to stay and teach (payoff: current real wage `w_p`); the **outside option** is to strike — give up a day's pay (cost `c`) for the expected Nash gain of collective pressure, which is proportional to the gap between the union's reference wage and the current offer. Strikes are the bargaining friction (Hicks paradox: no strikes under complete information); predicted strike propensity is `s_p = Λ(a + b·gap_p + g·prem_p)`.

**Measurement (province level, n = 24).** - `w_p`: CGECSE gross salary (primary teacher, 10 yrs seniority), quarterly, deflated by INDEC national CPI (datos.gob.ar API). - `gap_p` = 1 − w(2024)/w(2023): real-wage erosion vs the union's anchor (own recent peak). Ranges from **+42% (San Luis) to −6% (Santa Cruz)** — enormous cross-province variation in the 2024 adjustment. - `prem_p` = w_p / national weighted average − 1: calibrated bargaining-power proxy (under common F and r the Nash wage is monotone in β). - Outcomes from Aprender 2024 principals (11.2k schools): share rating **teacher absenteeism** moderate/grave (`dp32f≥3`) and share reporting **class suspensions** as a problem (`dp32h≥2`, the closest strike proxy).

## What the model run shows

Fractional-logit estimates (school-weighted) **reject the naive one-period prediction**: suspensions and absenteeism are *lower*, not higher, where 2024 erosion was worst (gap coefficient on suspensions −2.46, joint test of gap & premium χ² = 1088; on absenteeism −0.26, χ² = 59). The raw equilibrium triangle explains why:

| correlation (n=24, unweighted) | r         | p     |
|--------------------------------|-----------|-------|
| wage premium ↔ suspensions     | **+0.39** | 0.057 |
| wage erosion ↔ suspensions     | **−0.47** | 0.020 |
| wage erosion ↔ wage premium    | **−0.60** | 0.002 |

**Interpretation — the simultaneity *is* the finding.** The cross-section doesn't trace the strike supply curve; it traces the bargaining *equilibrium*. Provinces with militant unions (Patagonia: Neuquén, Santa Cruz, Tierra del Fuego, Río Negro — suspension shares 0.49–0.60) exercised the outside option **and it worked**: they hold wage premia of +24% to +66% and suffered essentially zero real erosion in 2024. Weak-bargaining provinces (San Luis, Jujuy, Catamarca, Formosa) absorbed 20–42% real cuts with few suspensions. This is exactly what Nash bargaining with heterogeneous β predicts once you let the threat be *exercised* on the equilibrium path: strikes defend wages, so observed erosion is endogenous to strike propensity. A one-way regression of strikes on erosion is unidentified; the system needs both equations.

Structural comparative statics (simulated logistic participation): strike propensity rises with the reference-wage gap and falls with the cost of striking `c` — consistent with Mendoza's *ítem aula* attendance bonus (raises `c`) cutting absence from \~19% to 5%.

**Policy reading for the statute memo:** absenteeism/strike exposure is not a morale accident; it is the equilibrium of a wage-bargaining game. Statute reforms that only change monitoring will shift `c`; durable reductions in lost class time require changing the bargaining environment itself (indexation/arbitration mechanisms that close the reference-wage gap without strikes).

## Honest limitations

- n = 24; the school-weighted GLM p-values overstate precision (regressors vary only at province level). Treat as descriptive of the equilibrium pattern.
- `dp32h` bundles strikes with weather/infrastructure closures; `dp32f` bundles strikes with sick leave. Principal perceptions, not audited days.
- `prem` as a β proxy assumes common fiscal capacity and outside option across provinces — rich Patagonian provinces violate this (oil royalties raise F, not just β); needs fiscal controls.
- One year of erosion (2023→2024); the reference wage anchor is assumed, not estimated.

## What would make this publishable-grade (datasets to fetch for me)

1.  **Province × year strike days** — CTERA records, Ministerio de Trabajo "conflictos laborales" series, or the Jaume & Willén (JoLE 2019) replication panel (1983–2014). This replaces dp32h with the real outside-option measure and (as a panel) identifies the strike equation from *within-province* wage shocks, breaking the simultaneity.
2.  **Presentismo/ítem aula policy dummies by province × year** (Mendoza 2016–, others) — direct measurement of `c`, and a clean diff-in-diff.
3.  **Provincial fiscal capacity**: education spending per student / royalty income (CGECSE gasto educativo; Ministerio de Economía provincial accounts) — separates F from β in the premium.
4.  **Union density / CTERA affiliate membership by province** — independent β proxy.
5.  **Paritaria (wage negotiation) calendars and offers vs settlements** — the offer-wage vs settled-wage gap is the true bargaining disagreement measure.
6.  EPH provincial private-sector wages (INDEC microdata) — a real outside option `r_p`.

## Files

- `04_nash_model.py` — wage panel build, GLM estimates, counterfactual, simulation
- `results_nash.txt`, `nash_province_panel.csv` — outputs
- Inputs: `data/salario_bruto_mg10.xlsx` (CGECSE), `data/cpi_nacional.csv` (INDEC via datos.gob.ar), Aprender 2024 directivos (dp32f/dp32h)
