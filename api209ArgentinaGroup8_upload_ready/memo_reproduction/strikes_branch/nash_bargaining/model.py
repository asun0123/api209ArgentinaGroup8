"""
Structural Nash bargaining model of teacher strikes and absenteeism.
Argentina, province level. API-209 / DEV-401 final exercise — experimental branch.

ECONOMIC SETUP
--------------
Each province-year, the teacher union (U) and the provincial government (G)
bargain over the real daily wage w (units: outside labor-market daily wage = 1).

  Agreement ("stay and teach"):   U gets w per school day, G gets v - w,
                                  where v = per-day political/social value of
                                  a staffed classroom (fiscal capacity proxy).
  Disagreement ("strike"):        U's flow  = b - chi_pay   (leisure/informal
                                  earnings b, minus docked pay and lost
                                  attendance bonus), G's flow = -c_g (political
                                  cost of a visible conflict).

1. FULL-INFORMATION NASH BENCHMARK
   w* = r_u + beta * (v + c_g - r_u),   r_u = b - chi_pay
   (beta = union bargaining power). Under full information the parties settle
   at w* and NO strike ever occurs (the Hicks paradox). Strikes therefore
   require an information friction:

2. SCREENING MODEL OF STRIKE INCIDENCE
   The union does not observe v; it believes v ~ N(mu_v, sigma_v).
   (sigma_v is driven by inflation and fiscal-transfer volatility: when prices
   move 10%+ per quarter, the union cannot tell whether "there is no money"
   is true or a bluff.) The union issues a demand w_d; G accepts iff
   v >= w_d - c_g. The union picks w_d to maximize

      EU(w_d) = P(accept) * w_d * T
              + (1 - P(accept)) * (w_settle * (T - tau) - chi_u * tau)

   where tau = expected strike length, chi_u = union's per-day cost of
   striking, w_settle = post-strike Nash settlement, T = school days.
   P(strike) = 1 - P(accept) at the optimum: strikes are an equilibrium
   screening device, more likely when sigma_v is high and chi_u is low.

3. STRIKE DURATION (war-of-attrition / screening length)
      tau = tau0 * sigma_v / (chi_u + c_g)
   Conflict lasts longer when uncertainty is high and per-day costs are low.

4. INDIVIDUAL ADHERENCE -> ABSENTEEISM LINK
   A strike call translates into classroom absence only if the individual
   teacher's participation constraint holds. Teacher i joins iff
      alpha * grievance + b - chi_pay + s_i > 0,  s_i ~ logistic (solidarity)
   giving an adherence rate in (0,1). Individual (licencia) absenteeism uses
   the same per-day cost chi_pay: generous statutory leave raises the base
   rate, attendance bonuses (presentismo, e.g. Mendoza's item aula) shrink it.

KEY POLICY PARAMETERS (map directly to statute coding, Task 1 of the exercise)
   dock        share of a strike day's pay actually docked (0..1)
   pres        attendance bonus as share of pay, lost if absent that month
               -> per-day leverage is ~20x because one absence forfeits the
               whole monthly bonus (this is why Mendoza's item aula moved
               absence from ~19% to ~5% with a ~10% bonus)
   leave_gen   statutory leave generosity index (0..1), from statute coding
   beta        union bargaining power (density / fragmentation)
"""

import numpy as np
from scipy.stats import norm

SCHOOL_DAYS = 185          # planned school days (memo 2: only ~155 happen)
PRES_LEVERAGE = 20.0       # one absence forfeits ~a month of bonus (22 paid days)
TAU0 = 30.0                # duration scale (calibrated: mean strike ~5-10 days)
KAPPA_ORG = 0.08           # union organizational cost per strike day (wage units)
ALPHA_GRIEV = 6.0          # weight of wage grievance in adherence
SOLIDARITY_SCALE = 0.8     # dispersion of individual solidarity shocks
LIC_BASE = 11.0            # licencia days/yr at leave_gen=0, no presentismo
LIC_SLOPE = 1.6            # proportional increase at leave_gen=1
LIC_PRES_DAMP = 9.0        # how strongly presentismo damps licencia use


def per_day_strike_cost(w0, dock, pres, b):
    """Teacher's net cost of one strike/absence day, in daily-wage units.
    Can be negative when pay is not docked and there is no attendance bonus:
    striking is then individually costless (get paid anyway) and yields b."""
    return (dock + pres * PRES_LEVERAGE) * w0 - b


W_FLOOR = 0.80             # long-run participation floor: a teacher can always
                           # QUIT the profession (the true outside option, as
                           # opposed to the strike, which is the disagreement
                           # ACTION inside the relationship). No statute can
                           # sustain a wage below the exit option for long.


def nash_wage(mu_v, beta, c_g, b, chi_pay, w_floor=W_FLOOR):
    """Full-information Nash bargaining wage (the benchmark settlement)."""
    r_u = b - np.maximum(chi_pay, 0.0)          # union disagreement flow
    w_star = r_u + beta * (mu_v + c_g - r_u)
    return np.maximum(w_star, w_floor)


def strike_block(w0, mu_v, sigma_v, beta, c_g, b, dock, pres,
                 rounds=1.0, grid_n=400):
    """Solve the union's optimal demand; return P(strike), duration,
    expected strike days per year, and the Nash benchmark wage."""
    chi_pay = per_day_strike_cost(w0, dock, pres, b)
    chi_u = KAPPA_ORG + np.maximum(chi_pay, -0.05)   # org. cost floors it
    chi_u = np.maximum(chi_u, 0.02)

    w_star = nash_wage(mu_v, beta, c_g, b, chi_pay)
    tau = TAU0 * sigma_v / (chi_u + c_g)             # expected strike length
    tau = np.clip(tau, 1.0, 60.0)

    # settlement if a strike happens: Nash wage at the truncated belief
    # (the union learns v was low); approximate with v | v < mu_v
    trunc_mean = mu_v - sigma_v * norm.pdf(0) / norm.cdf(0)
    w_settle = nash_wage(trunc_mean, beta, c_g, b, chi_pay)

    # union's demand problem on a grid
    w_grid = np.linspace(w0 * 0.9, mu_v + 3 * sigma_v, grid_n)
    p_acc = 1.0 - norm.cdf((w_grid - c_g - mu_v) / sigma_v)
    T = SCHOOL_DAYS
    eu = (p_acc * w_grid * T
          + (1 - p_acc) * (w_settle * (T - tau) - chi_u * tau))
    i = int(np.argmax(eu))
    w_d = w_grid[i]
    p_strike = 1.0 - p_acc[i]

    exp_strike_days = rounds * p_strike * tau
    return {
        "w_star": w_star, "w_demand": w_d, "p_strike": p_strike,
        "tau": tau, "strike_days": exp_strike_days, "chi_pay": chi_pay,
    }


def adherence(w0, w_star, chi_pay):
    """Share of teachers who actually join a called strike (logistic)."""
    grievance = np.maximum((w_star - w0) / np.maximum(w0, 1e-9), 0.0)
    z = (ALPHA_GRIEV * grievance - chi_pay) / SOLIDARITY_SCALE
    return 1.0 / (1.0 + np.exp(-z))


def licencia_days(leave_gen, pres):
    """Individual absence days/yr from statutory leave use."""
    base = LIC_BASE * (1.0 + LIC_SLOPE * leave_gen)
    return base / (1.0 + LIC_PRES_DAMP * pres * PRES_LEVERAGE / 20.0 * 2.0)


def solve_province(row):
    """row: dict-like with w0, mu_v, sigma_v, beta, c_g, b, dock, pres,
    leave_gen, rounds. Returns full output dict."""
    sb = strike_block(row["w0"], row["mu_v"], row["sigma_v"], row["beta"],
                      row["c_g"], row["b"], row["dock"], row["pres"],
                      rounds=row.get("rounds", 1.0))
    adh = adherence(row["w0"], sb["w_star"], sb["chi_pay"])
    lic = licencia_days(row["leave_gen"], row["pres"])
    strike_absence = sb["strike_days"] * adh
    lost = strike_absence + lic
    return {
        **sb,
        "adherence": adh,
        "licencia_days": lic,
        "strike_absence_days": strike_absence,
        "total_lost_days": lost,
        "avg_day_absence_pct": 100.0 * lost / SCHOOL_DAYS,
        "grievance_gap_pct": 100.0 * max(sb["w_star"] - row["w0"], 0.0)
                             / max(row["w0"], 1e-9),
    }
