# Model fact sheet for the deck (slides 5 and 8)

For the deck author. Three parts: what the model actually says (so the
diagram is right), what is assumed vs tested (so the hedging is precise
instead of blanket), and the mechanics behind each scenario bar (so the
numbers stop looking magical). Exact replacement sentences at the end.

## 1. The correct picture: one game, four regimes

THE GAME (same in every province):
1. Nature decides if the province's fiscal state is High (prob p) or Low.
2. Low offers the cut g_L (all it can pay). High offers g_H honestly or
   BLUFFS (offers g_L, pleads poverty) with probability beta.
3. The union sees only the offer. After ANY low offer — bluff or genuine,
   it cannot tell which — it strikes with THE SAME probability q.
   This is the one thing the current slide-5 diagram gets wrong: it
   attaches "screening strike" to the bluff branch and "protest" to the
   genuine branch, as if the union knows which it faces. It doesn't.
   A screening strike hits truly broke provinces too; that cost is why
   screening works.

THE REGIMES (which equilibrium a province lands in, by parameters):
- DETERRED  strike too costly (chi high): no strikes, government lowballs
  freely, wages erode quietly. (Mendoza-type.)
- QUIET     prior p too low (rarely hidden money): same observables.
- SCREENING interior mix: bluff rate beta* and strike response q* both
  strictly between 0 and 1; strikes are the union's lie detector.
- PROTEST   chi + g_L < 0: a strike day (keep ~full pay, earn b informally)
  beats a worked day at the cut wage, so the union strikes even against a
  province KNOWN to be broke. Most provinces are here in the current
  austerity era. "Protest" is a REGIME, not a branch of the game.

Suggested fix for the slide: either draw the game once with the dashed
information set around the two union nodes (our fig4 does this), or draw
a 2x2 regime map — do not mix the two pictures in one diagram.

## 2. Assumed vs calibrated vs tested (replace blanket hedges with this)

ASSUMED (judgment, pending Task 1 statute coding):
- Strike-cost flags chi (docking, presentismo, informal earnings b).
- Payoff structure of the game itself.

CALIBRATED (fitted, carries no cross-province information):
- tau = 15 days/conflict — ONE scalar, fitted so the NATIONAL MEAN of
  predicted strike days matches the data. R = 2 rounds/yr fixed.

TESTED (free to fail, did not):
- Cross-province ranking: predicted vs observed strike days 2005-14,
  r = 0.72, Spearman 0.69, n = 24. Calibration cannot produce this;
  it only sets the level.
- Ablation: replace ALL judgmental chi flags with the national median —
  fiscal data alone still gives r = 0.61. The fit is not the priors.
- Mechanism signature: across provinces, strike days track the
  VOLATILITY of provincial revenues (standardized beta = 0.53, p = 0.006),
  not their LEVEL (p = 0.29); and within province, strikes do not respond
  to this year's or last year's revenue shock. Strikes live where budgets
  are hard to read — exactly what the information story predicts, and
  hard to square with "strikes are about poverty."
- Structural MLE (appendix): tau = 8.8 (se 1.4), government cost of a
  strike day ~4x daily payroll (se 1.8), and the judgmental flags get
  down-weighted to ~25% (kappa = 0.25, se 0.20) — the estimation itself
  flags the flags.

## 3. Why each scenario bar moves (slide 8 mechanics)

- "Pay" (10% attendance supplement): NOT a 10% incentive. The bonus is
  monthly and lost after one absence, so one strike day forfeits roughly
  two days' pay (10% x ~22 paid days). That multiplies the cost of
  striking ~20x relative to the headline rate — which is why it flips
  Buenos Aires and Cordoba to zero (regime -> deterred).
- Neuquen under "Pay" RISES (8.2 -> 16.7): baseline Neuquen is protest
  (strikes only vs genuinely low states, 8.2 = (1-p) x tau x R). The
  penalty kills the protest condition but Neuquen's huge revenue swings
  (g_H - g_L spread) make screening profitable instead: the government
  starts bluffing (beta ~0.8) and the union calls bluffs. It is an
  equilibrium switch, not "attendance pay causes strikes" — present it
  as regime logic, not a point forecast.
- "Open" (verified accounts): deletes the bluff branch by construction,
  so screening strikes vanish; protest strikes (real shortfalls) are
  untouched. That is why Buenos Aires keeps 13.6 (protest) and Cordoba
  drops to 0 (screening).
- "Both": pay flips protest -> screening, open kills screening -> 0.
  The complementarity IS the policy point.

## 4. Drop-in replacement sentences

Slide 5, notes, replace the calibration hedge with:
  "One scalar (average conflict length) is calibrated to the national
  strike level; the cross-province ranking is not calibrated and matches
  observed strike days at r = 0.72. With every judgmental strike-cost
  input replaced by the national median, fiscal data alone still yield
  r = 0.61. Consistent with the information mechanism, strike days track
  the volatility of provincial revenues (beta = 0.53, p = 0.006), not
  their level, and do not respond to same-year budget shocks."

Slide 5, diagram caption:
  "After any low offer the union cannot tell a bluff from true poverty
  and strikes with the same probability against both; provinces differ
  in which equilibrium they occupy (deterred / quiet / screening /
  protest), not in the game they play."

Slide 8, notes, add before the bar walk-through:
  "The attendance supplement works through a cliff: the monthly bonus is
  lost after a single absence, so one strike day costs about two days'
  pay. Verified accounts remove only strikes whose purpose is to test an
  unverifiable poverty claim; strikes against genuine shortfalls remain
  and respond only to the wage itself. Neuquen's increase under pay-alone
  is an equilibrium switch into bluff-testing driven by its revenue
  volatility — read it as 'penalties alone are insufficient in volatile
  provinces,' not as a forecast."

## 5. Addendum (Dec 1): adjudicating the V3 bonus-rule sensitivity

The V3 teal sensitivity (bonus lost once per 15-day conflict) raised the
right question. The JW strike-count file answers it: 1983-2014 there were
5,614 provincial strike days across 1,322 episodes — MEAN EPISODE 4.25
DAYS (median province-year 2.7). Strikes are short scattered paros, so a
monthly-cliff bonus is forfeited roughly once per episode, i.e. per
strike day the bonus cost is ~22/4.25 = ~5.2x the bonus rate — between
the deck's two rules (ours 20x, teal ~1.5x), and both extremes are
artifacts.

Counterfactuals under the data-based rule (10% bonus, tau=15, R=2):
  Buenos Aires  13.6 -> 8.3  (screening; reduces, does NOT zero)
  Cordoba        5.2 -> 0.0  (quiet)
  Neuquen        8.2 -> 5.9  (screening; mild decline - the 16.7
                              "backfire" was an artifact of per-day
                              charging, and "no effect" an artifact of
                              once-per-conflict charging)

Clean message for the slide: the SAME bonus is strong against individual
absence (a licencia day is its own episode, so the ~20x cliff applies in
full - consistent with Mendoza) but only moderate against strikes
(short episodes dilute the cliff to ~5x). Attendance pay is an
absenteeism policy first, a strike policy second; transparency and the
wage floor remain the strike levers. Suggest replacing the teal bar with
this episode-based bar (or showing all three and saying the middle one
is the data-disciplined case).

Numbers in this sheet: run_tree.py and test_distrust.py outputs
(nash_bargaining/output/, test_distrust.py), estimate_structural.py for
the MLE row; addendum durations from
data/jw2019/number_teacher_strikes_1983_2014_no_national_strikes.dta.
All reproducible from the strikes_branch zip plus test_distrust.py.
