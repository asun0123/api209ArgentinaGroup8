from pathlib import Path
import os

"""Joint hypothesis testing + k-fold CV for Aprender 2024 secondary math scores.

Design
  - WLS with Aprender math weights (ponderM), SEs clustered by school (ID).
  - Predictors grouped in blocks; each block tested jointly = 0 (Wald/F).
  - 10-fold cross-validation grouped by school (no school straddles folds),
    comparing nested specifications by weighted RMSE / R2.

Blocks
  SES        : NSE_puntaje, mother's education dummies
  STUDENT    : sex, repeated grade, overage, migrant, has child, own absences
  STRUCTURE  : private sector, urban, province fixed effects
  TEACHTIME  : dp32f teacher absenteeism, dp32g teacher lateness,
               dp32h class suspensions, dp31 daily instruction hours
  RESOURCES  : dp32l infrastructure, dp32m materials, dp32n teacher training
  CLIMATE    : dp32i student conflicts, dp32j teacher-student ties,
               dp32k school-family ties
"""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import dmatrices
from sklearn.model_selection import GroupKFold

OUT = str(Path(__file__).resolve().parent)
rng = np.random.default_rng(209)

m = pd.read_parquet(f"{OUT}/aprender2024_merged.parquet")

# ---- construct analysis variables -----------------------------------------
m["female"]   = (m["ap03"] == 2).astype(float)
m["sex_x"]    = (m["ap03"] == 3).astype(float)
m["repeated"] = m["repitencia"].isin([1, 2]).astype(float)
m["overage"]  = m["sobreedad"].isin([2, 3, 4]).astype(float)
m["migrant"]  = (m["migracion"] == 1).astype(float)
m["haschild"] = (m["ap14"] == 1).astype(float)
m["private"]  = (m["sector"] == 2).astype(float)
m["urban"]    = (m["ambito"] == 2).astype(float)
m["absences"] = m["ap27"]                      # 1 none ... 6 thirty-plus
m["madre_ed"] = m["Nivel_Ed_Madre"]

need = ["mpuntaje", "ponderM", "ID", "jurisdiccion", "NSE_puntaje", "madre_ed",
        "female", "sex_x", "repeated", "overage", "migrant", "haschild",
        "absences", "private", "urban", "dp31",
        "dp32f", "dp32g", "dp32h", "dp32i", "dp32j", "dp32k",
        "dp32l", "dp32m", "dp32n"]
d = m.dropna(subset=[c for c in need if c not in ("female",)]).copy()
d = d[d["ap03"].notna()]
print(f"estimation sample: {len(d):,} students in {d['ID'].nunique():,} schools "
      f"({len(d)/len(m):.1%} of merged)")

BLOCKS = {
    "SES":       ["NSE_puntaje", "C(madre_ed)"],
    "STUDENT":   ["female", "sex_x", "repeated", "overage", "migrant",
                  "haschild", "C(absences)"],
    "STRUCTURE": ["private", "urban", "C(jurisdiccion)"],
    "TEACHTIME": ["dp32f", "dp32g", "dp32h", "dp31"],
    "RESOURCES": ["dp32l", "dp32m", "dp32n"],
    "CLIMATE":   ["dp32i", "dp32j", "dp32k"],
}
full_rhs = " + ".join(t for terms in BLOCKS.values() for t in terms)
formula = f"mpuntaje ~ {full_rhs}"

y, X = dmatrices(formula, d, return_type="dataframe")
w = d.loc[X.index, "ponderM"].values
groups = d.loc[X.index, "ID"].values
res = sm.WLS(y, X, weights=w).fit(cov_type="cluster",
                                  cov_kwds={"groups": groups})

# ---- joint tests ----------------------------------------------------------
def block_cols(block):
    pats = []
    for t in BLOCKS[block]:
        if t.startswith("C("):
            pats.append(t[:-1].replace("(", r"\(") )  # e.g. C\(madre_ed
        else:
            pats.append(rf"^{t}$")
    cols = [c for c in X.columns
            if any(pd.Series([c]).str.contains(p, regex=True)[0] for p in pats)]
    return cols

lines = []
lines.append(f"Estimation sample: {len(d):,} students, {d['ID'].nunique():,} schools")
lines.append(f"Weighted R2 (full model): {res.rsquared:.4f}")
lines.append(f"Outcome: mpuntaje  mean={d['mpuntaje'].mean():.1f}  sd={d['mpuntaje'].std():.1f}")
lines.append("")
lines.append("JOINT HYPOTHESIS TESTS (cluster-robust Wald, clusters = schools)")
lines.append(f"{'block':<12} {'k':>3} {'F':>10} {'p-value':>12}")
for b in BLOCKS:
    cols = block_cols(b)
    R = np.zeros((len(cols), X.shape[1]))
    for i, c in enumerate(cols):
        R[i, X.columns.get_loc(c)] = 1.0
    wt = res.wald_test(R, use_f=True, scalar=True)
    lines.append(f"{b:<12} {len(cols):>3} {float(wt.statistic):>10.1f} {float(wt.pvalue):>12.3g}")

# focused tests on the lost-class-time story
trio = ["dp32f", "dp32g", "dp32h"]
R = np.zeros((3, X.shape[1]))
for i, c in enumerate(trio):
    R[i, X.columns.get_loc(c)] = 1.0
wt = res.wald_test(R, use_f=True, scalar=True)
lines.append("")
lines.append(f"H0: absenteeism+lateness+suspensions all 0:  "
             f"F={float(wt.statistic):.1f}  p={float(wt.pvalue):.3g}")
tt = res.t_test("dp32f = 0")
lines.append(f"H0: teacher absenteeism (dp32f) alone = 0:   "
             f"b={np.ravel(tt.effect)[0]:.2f}  se={np.ravel(tt.sd)[0]:.2f}  "
             f"p={np.ravel(tt.pvalue)[0]:.3g}")

lines.append("")
lines.append("KEY COEFFICIENTS (full model, score points per unit)")
for c in ["dp32f", "dp32g", "dp32h", "dp31", "dp32l", "dp32m", "dp32n",
          "NSE_puntaje", "private", "urban", "female", "repeated"]:
    lines.append(f"  {c:<12} b={res.params[c]:>8.2f}  se={res.bse[c]:.2f}  "
                 f"p={res.pvalues[c]:.3g}")

# ---- k-fold CV ------------------------------------------------------------
SPECS = {
    "M1 SES only":              ["SES"],
    "M2 +student":              ["SES", "STUDENT"],
    "M3 +structure":            ["SES", "STUDENT", "STRUCTURE"],
    "M4 +teacher time":         ["SES", "STUDENT", "STRUCTURE", "TEACHTIME"],
    "M5 full":                  ["SES", "STUDENT", "STRUCTURE", "TEACHTIME",
                                 "RESOURCES", "CLIMATE"],
    "M5-TT (full w/o teacher time)": ["SES", "STUDENT", "STRUCTURE",
                                      "RESOURCES", "CLIMATE"],
}

yv = y.values.ravel()
gkf = GroupKFold(n_splits=10)
folds = list(gkf.split(X, yv, groups=groups))

def wls_fit_predict(cols, tr, te):
    Xtr, Xte = X.iloc[tr][cols].values, X.iloc[te][cols].values
    wtr = w[tr]
    WX = Xtr * np.sqrt(wtr)[:, None]
    Wy = yv[tr] * np.sqrt(wtr)
    beta, *_ = np.linalg.lstsq(WX, Wy, rcond=None)
    return Xte @ beta

lines.append("")
lines.append("10-FOLD CROSS-VALIDATION (folds grouped by school, ponderM-weighted)")
lines.append(f"{'model':<34} {'k':>4} {'CV RMSE':>9} {'CV R2':>8}")
base_var = np.average((yv - np.average(yv, weights=w)) ** 2, weights=w)
cv_results = {}
for name, blocks in SPECS.items():
    cols = ["Intercept"] + [c for b in blocks for c in block_cols(b)]
    sse, swt = 0.0, 0.0
    for tr, te in folds:
        pred = wls_fit_predict(cols, tr, te)
        err2 = (yv[te] - pred) ** 2
        sse += np.sum(w[te] * err2); swt += np.sum(w[te])
    mse = sse / swt
    cv_results[name] = (np.sqrt(mse), 1 - mse / base_var, len(cols) - 1)
    lines.append(f"{name:<34} {len(cols)-1:>4} {np.sqrt(mse):>9.2f} "
                 f"{1 - mse/base_var:>8.4f}")

report = "\n".join(lines)
print(report)
with open(f"{OUT}/results_math.txt", "w") as f:
    f.write(report + "\n")
