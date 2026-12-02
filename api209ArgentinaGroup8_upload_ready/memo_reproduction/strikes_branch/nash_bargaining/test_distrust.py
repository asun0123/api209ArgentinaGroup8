"""Falsification tests for the claim: 'strikes run on slow-moving beliefs
(distrust), not on same-year budgets.'

T1  Timing: within province, do strike days respond to this year's,
    last year's, or (placebo) NEXT year's revenue shock? Claim predicts:
    all three ~ zero. FE Poisson, SEs clustered by province.
T2  Observables: unions CAN see their real wage. Within province, do
    strikes respond to real-wage erosion? Claim predicts: yes (grievance
    is visible), even though revenue (invisible) doesn't move strikes.
    JW real wage 1995-2009 x provincial strike days.
T3  Volatility vs level: across provinces, mean strike days on revenue
    VOLATILITY (sd) and LEVEL (mean), standardized. Claim predicts
    volatility >> level (noise is what makes bluffs possible).
"""

import numpy as np
import pandas as pd
import warnings
import statsmodels.api as sm
import statsmodels.formula.api as smf
from pathlib import Path

from estimate_structural import build_panel
from build_tree_inputs import JW_MAP

warnings.filterwarnings("ignore")
ROOT = Path(__file__).parent.parent

panel = build_panel().sort_values(["province", "year"])
panel["rel_g_lag"] = panel.groupby("province")["rel_g"].shift(1)
panel["rel_g_lead"] = panel.groupby("province")["rel_g"].shift(-1)

print("=" * 72)
print("T1: within-province timing (FE Poisson, days on revenue shocks)")
sub = panel.dropna(subset=["rel_g", "rel_g_lag", "rel_g_lead"])
m = smf.glm("days ~ rel_g + rel_g_lag + rel_g_lead + C(province)",
            data=sub, family=sm.families.Poisson()
            ).fit(cov_type="cluster", cov_kwds={"groups": sub["province"]})
for v in ["rel_g", "rel_g_lag", "rel_g_lead"]:
    b, se, p = m.params[v], m.bse[v], m.pvalues[v]
    eff = b * 0.10 * sub["days"].mean()
    print(f"  {v:11s} b={b:6.2f} (se {se:4.2f}, p={p:.2f})  "
          f"-> a 10pp revenue shock moves ~{eff:+.1f} days/yr")
print(f"  n={len(sub)} province-years, {sub.province.nunique()} provinces")

print("=" * 72)
print("T2: within-province grievance (FE Poisson, days on real-wage erosion)")
tw = pd.read_stata(ROOT / "data/jw2019/Teacher_wages_and_strikes.dta")
tw = tw[tw.province != "National Strikes"].copy()
tw["province"] = tw.province.replace(JW_MAP)
dl = pd.read_stata(
    ROOT / "data/jw2019/Day_lost_by_year_1983_2014_no_national_strikes.dta")
dl["province"] = dl.province.replace(JW_MAP)
long = dl.melt(id_vars=["province"],
               value_vars=[c for c in dl.columns if c.startswith("days_lost_")],
               var_name="year", value_name="days_prov")
long["year"] = long.year.str.replace("days_lost_", "").astype(float)
w = tw.dropna(subset=["Wage"]).merge(long, on=["province", "year"])
w = w.sort_values(["province", "year"])
w["erosion"] = -w.groupby("province")["Wage"].transform(
    lambda s: np.log(s).diff())          # + = real wage fell vs last year
w = w.dropna(subset=["erosion", "days_prov"])
m2 = smf.glm("days_prov ~ erosion + C(province)", data=w,
             family=sm.families.Poisson()
             ).fit(cov_type="cluster", cov_kwds={"groups": w["province"]})
b, se, p = m2.params["erosion"], m2.bse["erosion"], m2.pvalues["erosion"]
print(f"  erosion  b={b:5.2f} (se {se:4.2f}, p={p:.4f})")
print(f"  -> a 10% real-wage CUT raises strikes by ~{(np.exp(b*0.10)-1)*100:.0f}%"
      f" (~{(np.exp(b*0.10)-1)*w['days_prov'].mean():+.1f} days on a mean of "
      f"{w['days_prov'].mean():.1f})")
print(f"  n={len(w)} province-years, {int(w.year.min())}-{int(w.year.max())}")

print("=" * 72)
print("T3: across provinces - volatility vs level of revenues (standardized OLS)")
cs = panel.groupby("province").agg(days=("days", "mean"),
                                   vol=("rel_g", "std"),
                                   lev=("rel_g", "mean")).reset_index()
for c in ["days", "vol", "lev"]:
    cs[c + "_z"] = (cs[c] - cs[c].mean()) / cs[c].std()
m3 = smf.ols("days_z ~ vol_z + lev_z", data=cs).fit(cov_type="HC1")
for v in ["vol_z", "lev_z"]:
    print(f"  {v:6s} beta={m3.params[v]:5.2f} (se {m3.bse[v]:4.2f}, "
          f"p={m3.pvalues[v]:.3f})")
print(f"  R2={m3.rsquared:.2f}, n=24 provinces")
