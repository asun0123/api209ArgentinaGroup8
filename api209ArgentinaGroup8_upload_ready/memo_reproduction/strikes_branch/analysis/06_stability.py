from pathlib import Path
import os

"""Stability check: repeated small-sample regressions.

Draw R stratified random subsamples (by province) of size n from the 317k
estimation sample, refit the full model (M5) on each, and record for every
focal coefficient: share of draws with p<0.05, sign consistency, and the
median estimate. Significance that survives at n=1,000 reflects effects large
enough to matter; stars that only appear at n=317k do not.

Note: at n~1,000 students spread over ~10k schools there is at most one
student per school, so school clustering is moot; HC1 robust SEs are used.
"""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import dmatrices

OUT = str(Path(__file__).resolve().parent)
rng = np.random.default_rng(209)

m = pd.read_parquet(f"{OUT}/aprender2024_merged.parquet")
m["female"]   = (m["ap03"] == 2).astype(float)
m["sex_x"]    = (m["ap03"] == 3).astype(float)
m["repeated"] = m["repitencia"].isin([1, 2]).astype(float)
m["overage"]  = m["sobreedad"].isin([2, 3, 4]).astype(float)
m["migrant"]  = (m["migracion"] == 1).astype(float)
m["haschild"] = (m["ap14"] == 1).astype(float)
m["private"]  = (m["sector"] == 2).astype(float)
m["urban"]    = (m["ambito"] == 2).astype(float)
m["absences"] = m["ap27"]
m["madre_ed"] = m["Nivel_Ed_Madre"]

need = ["mpuntaje", "ponderM", "ID", "jurisdiccion", "NSE_puntaje", "madre_ed",
        "ap03", "repitencia", "sobreedad", "migracion", "ap14", "ap27",
        "sector", "ambito", "dp31", "dp32f", "dp32g", "dp32h", "dp32i",
        "dp32j", "dp32k", "dp32l", "dp32m", "dp32n"]
d = m.dropna(subset=need).copy()

FORM = ("mpuntaje ~ NSE_puntaje + C(madre_ed) + female + sex_x + repeated + "
        "overage + migrant + haschild + C(absences) + private + urban + "
        "C(jurisdiccion) + dp32f + dp32g + dp32h + dp31 + dp32l + dp32m + "
        "dp32n + dp32i + dp32j + dp32k")

FOCAL = ["dp32f", "dp32g", "dp32h", "dp31", "dp32l", "dp32m", "dp32n",
         "dp32i", "dp32j", "dp32k", "NSE_puntaje", "private", "urban",
         "female", "repeated", "overage", "haschild", "migrant"]

def one_draw(n):
    # proportional stratified sample by province
    samp = (d.groupby("jurisdiccion", group_keys=False)
              .apply(lambda g: g.sample(
                  n=max(2, int(round(n * len(g) / len(d)))), random_state=rng.integers(1e9))))
    y, X = dmatrices(FORM, samp, return_type="dataframe")
    r = sm.OLS(y, X).fit(cov_type="HC1")
    return {v: (r.params[v], r.pvalues[v]) for v in FOCAL if v in r.params}

R = 200
results = {}
for n in (1000, 5000):
    draws = [one_draw(n) for _ in range(R)]
    rows = {}
    for v in FOCAL:
        b = np.array([dr[v][0] for dr in draws])
        p = np.array([dr[v][1] for dr in draws])
        rows[v] = {
            "med_b": np.median(b),
            "sig05": np.mean(p < .05),
            "sign_cons": max(np.mean(b > 0), np.mean(b < 0)),
        }
    results[n] = pd.DataFrame(rows).T

tab = results[1000].join(results[5000], lsuffix="_n1k", rsuffix="_n5k")
tab = tab.sort_values("sig05_n5k", ascending=False)
LABEL = {"dp32f": "Teacher absenteeism", "dp32g": "Teacher lateness",
         "dp32h": "Class suspensions", "dp31": "Daily hours",
         "dp32l": "Infrastructure", "dp32m": "Lack of materials",
         "dp32n": "Training deficit", "dp32i": "Student conflicts",
         "dp32j": "Teacher-student ties", "dp32k": "School-family ties",
         "NSE_puntaje": "SES index", "private": "Private school",
         "urban": "Urban", "female": "Female", "repeated": "Repeated grade",
         "overage": "Overage", "haschild": "Has child", "migrant": "Migrant"}
tab.index = [LABEL[i] for i in tab.index]

hdr = (f"STABILITY SELECTION: {R} stratified draws, full model (M5), OLS+HC1\n"
       f"{'variable':<22} {'med b':>8} {'%sig':>6} {'sign':>6}   "
       f"{'med b':>8} {'%sig':>6} {'sign':>6}\n"
       f"{'':<22} {'----- n=1,000 -----':>22}   {'----- n=5,000 -----':>22}")
lines = [hdr]
for v, r in tab.iterrows():
    lines.append(f"{v:<22} {r.med_b_n1k:>8.2f} {r.sig05_n1k:>6.0%} "
                 f"{r.sign_cons_n1k:>6.0%}   {r.med_b_n5k:>8.2f} "
                 f"{r.sig05_n5k:>6.0%} {r.sign_cons_n5k:>6.0%}")
report = "\n".join(lines)
print(report)
with open(f"{OUT}/results_stability.txt", "w") as f:
    f.write(report + "\n")
