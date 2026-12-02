# Nash bargaining model of teacher strikes and absenteeism (experimental branch)

Argentina final exercise, Option 1. This branch complements the regression fork:
instead of estimating associations, it writes down *why* strikes happen and asks
which statute levers (Task 1 coding dimensions) should move them.

**Status: the model is now an explicit GAME TREE calibrated on real data**
(see "Game-tree version" below). The continuous screening model (`model.py`)
is retained as the smooth-comparative-statics appendix version.

## Files

| File | What it is |
|---|---|
| `game_tree.py` | **Main model**: bargaining as an extensive-form game, PBE by backward induction (four regimes: deterred / quiet / screening / protest) |
| `build_tree_inputs.py` | Builds `tree_inputs.csv` from the real datasets (AIF fiscal series, JW strike panel, CGECSE/Aprender panel from the regression fork) |
| `run_tree.py` | Calibrates τ, solves all 24 provinces in both eras, validation + counterfactuals, figs 4–6 |
| `tree_inputs.csv` | Real per-province inputs (fiscal states, observed strike days, wage gap/premium, Aprender outcomes) + statute-cost priors |
| `model.py` | Continuous screening model (first version; appendix) |
| `province_inputs.csv` | Illustrative inputs for `model.py`; also carries the `dock/pres/b` statute priors used by the tree |
| `run_model.py` | Runs the continuous version (figs 1–3) |
| `output/results_tree.csv` | Per-province tree results, both eras |
| `output/fig4..fig6.png` | The game tree, validation scatter, policy counterfactuals |

Run with `python3 build_tree_inputs.py && python3 run_tree.py`.

## Game-tree version: model, data, results

**Tree.** Nature draws the province's fiscal state (High w.p. p, Low w.p. 1−p).
The government knows the state; the union knows only p. The Low type offers the
cut g_L it can afford; the High type offers g_H honestly or *bluffs* (pleads
poverty, offers g_L). After a stingy offer the union — which cannot tell a bluff
from true poverty (one information set) — accepts or strikes τ days at per-day
cost χ (docked pay + lost attendance bonus − informal earnings); the strike
reveals the state and settles at the true Nash raise. PBE delivers four regimes:

- **deterred** (χ kills D_H): union never strikes, government always bluffs, wages erode quietly — Mendoza today;
- **quiet** (prior p too low to ever justify striking): same observables as deterred;
- **screening** (interior): High bluffs w.p. β*, union answers stingy offers with strikes w.p. q* — strikes are equilibrium information devices;
- **protest** (χ + g_L < 0): striking beats working at the cut wage even against a *known*-broke province; all strikes are against true Low states — most provinces in the 2015–25 austerity era.

**Real inputs.** Fiscal states (p, g_H, g_L) from the AIF provincial revenue
series 2005–2025 (growth *relative to the national consolidated*, which
differences out inflation); observed strike days from the Jaume–Willén
openICPSR panel (means 2005–14); wages and Aprender 2024 outcomes from the
regression fork's panel (CGECSE, dp32f, dp32h). Still priors, not data: the
statute-cost flags χ (docking, presentismo) — to be replaced by the Task 1
statute coding.

**Calibration.** τ = 15 days/conflict (fitted to the national mean), R = 2
negotiation rounds/yr, m = 0.5, s_g = 1.0 fixed.

**Validation.** Predicted vs observed strike days 2005–14 across 24 provinces:
**r = 0.72, ρ = 0.69** (p ≈ 0.0001), national mean 8.8 vs 8.6 days/yr.
Ablation: with χ fixed at the national median (no hand-coded input at all),
real fiscal states alone give r = 0.61; χ alone gives r = 0.66 — the fit is
not an artifact of the militancy-informed priors. Current-era P(strike) vs
Aprender'24 suspensions is weak (r = 0.15): the model itself explains why —
the 2024 austerity shock pushes most provinces into the *protest* regime,
which compresses cross-province variation (and dp32h suspensions mix strikes
with weather/infrastructure closures).

**Headline counterfactual finding (fig 6): the same statute clause does
different things in different provinces.** Full docking or an ítem-aula bonus
eliminates predicted strikes in fiscally stable provinces (Buenos Aires,
Córdoba — and matches Mendoza's actual experience), but in high-volatility
Neuquén the same penalties *shift conflict into bluff-and-screen bargaining*
(government bluffing rises to β ≈ 0.8) instead of eliminating it. Mechanism:
in a mixed equilibrium the union's strike rate q* is pinned by the
*government's* indifference, so raising the union's cost moves bluffing, not
striking, until the penalty is large enough to flip the regime entirely.
Policy translation: attendance incentives are not transplantable one-for-one;
in volatile provinces they must be paired with **fiscal transparency**
(verifiable provincial accounts kill the bluff branch — screening strikes
vanish by construction), while transparency does nothing about protest
strikes, which require the wage floor itself. A caveat belongs next to this
result: knife-edge mixed-equilibrium comparative statics are fragile; present
the regime-switch logic, not the point estimates.

## The model in one page

Each province-year, the union and the provincial government bargain over the
real wage `w` (outside labor-market wage = 1).

- **Agreement ("stay and teach")**: teacher gets `w` per day; government gets
  `v − w`, where `v` is its valuation of a staffed classroom (fiscal capacity).
- **Disagreement ("strike")**: teacher gets `b − χ` per day (informal
  earnings/leisure `b`, minus docked pay and lost attendance bonus `χ`);
  government pays political cost `c_g`.
- **Full-information Nash benchmark**: `w* = r_u + β(v + c_g − r_u)`,
  `r_u = b − χ`, floored by the *exit* option (teachers can quit the
  profession — the true outside option, distinct from the strike, which is the
  disagreement *action* inside an ongoing relationship).
- **Hicks paradox and its resolution**: with full information the parties
  settle at `w*` and strikes never happen. Strikes appear only because the
  union cannot observe `v` (is "there is no money" true, or a bluff?) — with
  Argentine inflation, `v` is genuinely noisy. The union's optimal wage demand
  then triggers a strike with positive probability: strikes are an
  equilibrium *screening device*.
- **Duration** rises with uncertainty `σ_v` and falls with both sides'
  per-day conflict costs (war-of-attrition logic).
- **Adherence**: a strike call becomes classroom absence only when the
  individual teacher's payoff favors joining (grievance + solidarity shock vs
  per-day cost `χ`). The same `χ` governs individual `licencia` use — this is
  the bridge from strikes to overall absenteeism.

### Predictions (all visible in `fig1`–`fig3`)

1. Strike days fall as the actual wage approaches the Nash benchmark
   ("grievance gap" closes). Raising pay without touching anything else
   does reduce conflict — but at full fiscal cost.
2. Docking strike-day pay and (especially) attendance bonuses collapse both
   strike adherence and licencia absence. The leverage is mechanical: a ~10%
   monthly bonus lost after one absence is worth ~2 days' pay per absence day
   — which is why Mendoza's *ítem aula* moved absence from ~19% to ~5%
   while pure wage increases of similar fiscal size would not.
3. Inflation/fiscal uncertainty is a first-order driver of strike incidence
   and duration — consistent with strikes clustering in high-inflation years
   and in royalty-dependent provinces (Santa Cruz, Chubut) with volatile
   revenues *despite* high wage levels.
4. Wage level and conflict are therefore **not** monotonically related across
   provinces: Patagonia combines high `w0` with high predicted conflict
   (volatility + strong unions + weak docking), while Formosa/Santiago
   combine modest wages with low conflict (tight docking, weak unions, low
   political cost of ignoring a strike).

### Validation against qualitative anchors (illustrative run)

Provinces coded as historically militant average ~16 predicted strike days/yr
vs ~5 (medium) and ~2 (low); national mean ~8.7 (Jaume & Willén 2019 imply
~7.3/yr over 1983–2014); Mendoza-type presentismo province ~4% average-day
absence vs ~20–25% in militant no-docking provinces (Memo 2 anchors: 5% /
19–25%). These are *calibration targets hit by construction*, not findings —
the point of the real data is to test the cross-province ranking the model
produces.

## Structural estimation (estimate_structural.py)

MLE of (τ, S, κ) on the province×year panel 2006–14 (n = 216; outcome =
**provincial** strike days from the JW no-national-strikes file — national
CTERA paros hit all provinces and are outside a provincial bargaining model).
Ex-ante Poisson likelihood (the union never observes the state — the model's
own information structure); grid + Nelder–Mead because regime switches make
the surface non-smooth; cluster bootstrap (provinces, B=200).

| Parameter | Estimate | Boot SE | Reading |
|---|---|---|---|
| τ (days/conflict) | 8.75 | 1.39 | ~2-week conflict per episode |
| S (gov cost/strike-day) | 3.95 | 1.84 | political cost ≈ 4× the daily wage bill |
| κ (scale on χ flags) | 0.25 | 0.20 | data discount the hand-coded statute penalties to ~¼ |

Fit: logL −3419.6 (AIC) vs constant rate −3320.4 — the 3-parameter structure
beats 1 free mean; province FE (24 params) remains better (−3938), as it must.
Two honest tensions to report: (1) MLE matches levels exactly (7.5 vs 7.5
days) but ranks worse (r = 0.41) than the rank-targeted calibration (r = 0.71
on the same provincial-only outcome) — likelihood weights big-strike cells,
calibration weighted ordering; (2) the *conditional-on-realized-state*
likelihood is strongly rejected (AIC −875): observed strikes barely track
same-year revenue (8.2 days in bad vs 6.7 in good years) — strikes run on
slow-moving beliefs, exactly the model's information assumption, and κ≈0.25
says the χ priors were overweighted — the input most in need of the real
Task 1 statute coding.

## Honest critique of this idea (read before investing more)

1. **Strikes ≠ absenteeism.** Memo 2's "155 of 185 days" mixes collective
   strike days with individual licencia absence. These have different
   economics (bargaining vs moral hazard) and different statute levers
   (docking rules vs leave/presentismo rules). The model handles both but
   only because it bolts an individual participation margin onto the
   bargaining core. Keep the two outcomes separate in any empirical work.
2. **The Hicks paradox is a feature here, not a bug** — but you must say it.
   A plain Nash bargaining model *cannot* predict strikes; you need the
   asymmetric-information extension. The upside: it gives you a testable,
   Argentina-appropriate hypothesis (strike days ↑ with inflation surprise /
   fiscal volatility) that a reduced-form regression would treat as a control.
3. **The union is not a unitary actor.** CABA has ~17 teacher unions; rivalry
   between unions can *raise* strike frequency (outbidding) rather than
   reflect bargaining power. Fragmentation enters here only through β;
   a richer model would make it a separate force with the opposite sign.
4. **Bargaining is two-tier.** Since 2008 a national paritaria set a wage
   floor, and FONID (national salary fund) paid part of every teacher's wage
   until it was eliminated in January 2024. That elimination is the closest
   thing to a natural experiment this setting offers: a sudden, nationally
   imposed drop in the effective floor, with provinces differing in how much
   they compensated. Worth exploiting in the regression fork too.
5. **Parameters are not identified separately** from aggregate strike data
   alone (β, c_g, σ_v all shift incidence the same direction). Discipline the
   calibration: take `χ` (docking, presentismo) directly from statute coding,
   `b` from EPH informal wages, σ_v from fiscal/inflation data, and let only
   β and c_g be fitted. Report sensitivity, not point estimates.
6. **Endogenous statutes.** Docking rules exist *because* provinces had
   conflict. Cross-province correlation between docking and low strikes can
   run either way; the model is a coherence check on signs and magnitudes,
   not causal identification. The final exercise explicitly blesses this
   framing ("credible causal estimation… falls outside the scope").
7. **Grading risk (API-209).** The rubric rewards "appropriate statistical
   tools", not model complexity. This branch earns its place only if it (a)
   generates the hypotheses the regression fork tests, and (b) produces one
   or two memorable figures (fig1b/fig2) that translate statute provisions
   into predicted class-time. If it stays a theory toy with invented inputs,
   cut it or demote it to a technical-appendix box.

## How to make it real: data wishlist (fetch and upload)

Priority order; items 1–3 make the model estimable, the rest refine it.

1. **Strike days by province-year** (the outcome). Options:
   - Jaume & Willén (2019) replication files, *Journal of Labor Economics*
     37(4) — province × year strike days 1983–2014 (openICPSR/journal site).
   - Ministerio de Trabajo, *Conflictos laborales* quarterly series
     (2006–present): strikes, strikers, days not worked, by province and
     sector — filter "Enseñanza".
   - CTERA's own conflict records / Observatorio AxE "días de clase" reports
     for recent years.
2. **CGECSE teacher salary series** (province × semester, with/without FONID,
   gross/net, for the reference "maestro de grado, 10 yrs seniority") — link
   already in the exercise doc. Gives `w0` and, via deflation, the real-wage
   erosion between paritaria rounds.
3. **EPH microdata (INDEC)** — provincial wages of comparable
   tertiary-educated workers (gives the outside-option denominator for `w0`
   and informal daily earnings `b`).
4. **Statute coding from your own Task 1** — docking/presentismo provisions,
   leave generosity, tenure rules, per province. This is the bridge that
   makes the branch *part of the assignment* rather than a side quest:
   dimension 4 (Conditions) → `dock`, `pres`, `leave_gen`; dimension 2/3 →
   whether non-wage career rewards lower the wage grievance.
5. **Provincial fiscal data** (Ministerio de Economía, DNAP): own revenues +
   coparticipación per student, volatility → `mu_v`, `sigma_v`.
6. **Inflation** (INDEC IPC, regional) → uncertainty proxy and real-wage
   deflator.
7. **Union structure**: number of recognized teacher unions per province,
   paritaria dates/outcomes (press-based is fine) → β and fragmentation.
8. **Absenteeism**: PISA 2022 school questionnaire (principal-reported
   teacher absenteeism, Argentina oversample), Aprender principal/teacher
   questionnaires; provincial administrative data where published (Córdoba,
   Mendoza, Neuquén figures cited in Memo 2).
9. **Mendoza ítem aula**: Dirección General de Escuelas absence series
   pre/post 2016 — the single best calibration target for the `χ` leverage.

With 1–3 + 5–6 the natural estimation is a panel: strike days on real-wage
gap, inflation surprise, docking regime, and election years — with the model
supplying the functional form and the interpretation of coefficients.
