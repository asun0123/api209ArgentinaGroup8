from pathlib import Path
import os

"""Robustness: (a) language scores as outcome, (b) teacher absenteeism as
category dummies instead of a linear 1-4 scale."""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import dmatrices

OUT = str(Path(__file__).resolve().parent)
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

base = ("NSE_puntaje + C(madre_ed) + female + sex_x + repeated + overage + "
        "migrant + haschild + C(absences) + private + urban + C(jurisdiccion) + "
        "dp32g + dp32h + dp31 + dp32l + dp32m + dp32n + dp32i + dp32j + dp32k")

need = ["ponderM", "ponderL", "ID", "jurisdiccion", "NSE_puntaje", "madre_ed",
        "ap03", "repitencia", "sobreedad", "migracion", "ap14", "ap27",
        "sector", "ambito", "dp31", "dp32f", "dp32g", "dp32h", "dp32i",
        "dp32j", "dp32k", "dp32l", "dp32m", "dp32n"]

def run(outcome, wcol, rhs, label):
    d = m.dropna(subset=need + [outcome, wcol]).copy()
    y, X = dmatrices(f"{outcome} ~ {rhs}", d, return_type="dataframe")
    res = sm.WLS(y, X, weights=d.loc[X.index, wcol].values).fit(
        cov_type="cluster", cov_kwds={"groups": d.loc[X.index, "ID"].values})
    print(f"\n== {label} ==  n={len(X):,}  R2={res.rsquared:.4f}")
    for c in X.columns:
        if "dp32f" in c or c in ("dp31",):
            print(f"  {c:<22} b={res.params[c]:>7.2f} se={res.bse[c]:.2f} "
                  f"p={res.pvalues[c]:.3g}")
    fcols = [c for c in X.columns if "dp32f" in c]
    if len(fcols) > 1:
        R = np.zeros((len(fcols), X.shape[1]))
        for i, c in enumerate(fcols):
            R[i, X.columns.get_loc(c)] = 1.0
        wt = res.wald_test(R, use_f=True, scalar=True)
        print(f"  joint F (dp32f dummies) = {float(wt.statistic):.1f}  "
              f"p={float(wt.pvalue):.3g}")

run("mpuntaje", "ponderM", base + " + dp32f", "MATH, linear dp32f (baseline)")
run("mpuntaje", "ponderM", base + " + C(dp32f)", "MATH, dp32f as dummies (ref: not a problem)")
run("lpuntaje", "ponderL", base + " + dp32f", "LANGUAGE, linear dp32f")
