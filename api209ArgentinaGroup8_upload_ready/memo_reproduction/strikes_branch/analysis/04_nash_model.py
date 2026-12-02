from pathlib import Path
import os

"""Nash bargaining model of teacher absenteeism — experimental branch.

THE MODEL
Players: in each province p, the teachers' union and the provincial government
bargain over the real wage. The generalized Nash solution is
    w*_p = r + beta_p (F_p - r),
with r the teachers' outside (labor-market) option, F_p the province's fiscal
capacity per teaching post, and beta_p union bargaining power.

A teacher's MAIN OPTION is to stay and teach, with payoff = current real wage
w_p. The OUTSIDE OPTION is to strike: give up a day's pay (cost c) in exchange
for the expected bargaining gain of collective pressure, which under Nash is
proportional to the gap between the union's reference (entitlement) wage and
the current offer. With complete information strikes never happen (Hicks
paradox); strikes arise when erosion of the real wage opens a gap between the
reference wage and the offer faster than bargaining can close it.

Strike propensity (share of teacher-days on strike / strike-driven absence):
    s_p = Lambda( a + b * gap_p + g * prem_p )            (logistic)
where
    gap_p  = 1 - w_p(2024) / w_p(2023)   real-wage erosion vs the reference
             year (the union's anchor = own recent peak wage),
    prem_p = w_p / w_national - 1        calibrated bargaining-power proxy:
             under common F and r, the Nash wage is monotone in beta_p, so the
             observed wage premium identifies relative bargaining power.

MEASUREMENT
    w_p: CGECSE gross salary, primary Maestro de Grado 10 yrs seniority
         (quarterly, deflated by INDEC national CPI).
    Strike / absence outcomes (Aprender 2024 principals, province aggregates):
         dp32f >= 3: teacher absenteeism a moderate/grave problem
         dp32h >= 2: class suspensions at least a minor problem (strike proxy)

OUTPUTS: calibrated parameters, fit, counterfactual (restore 2023 real wage),
and a comparative-statics simulation of the structural model.
"""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm

DATA = str(Path(os.environ.get("APRENDER2024_DATA_DIR", Path(__file__).resolve().parents[1] / "data")))
OUT = str(Path(__file__).resolve().parent)

# ---- 1. real wages by province --------------------------------------------
raw = pd.ExcelFile(f"{DATA}/salario_bruto_mg10.xlsx").parse(0, header=None)
years = raw.iloc[5, :].tolist()
months = raw.iloc[6, :].tolist()
MESN = {"marzo": 3, "junio": 6, "septiembre": 9, "diciembre": 12}
cols = []
cur_year = None
for j in range(2, raw.shape[1]):
    if pd.notna(years[j]):
        cur_year = int(years[j])
    if pd.notna(months[j]) and months[j] in MESN:
        cols.append((j, cur_year, MESN[months[j]]))

prov_rows = range(7, 32)  # 24 jurisdictions + weighted national average
recs = []
for i in prov_rows:
    name = str(raw.iloc[i, 1]).split(" (")[0].strip()
    for j, yr, mo in cols:
        v = raw.iloc[i, j]
        if pd.notna(v):
            recs.append((name, yr, mo, float(v)))
w = pd.DataFrame(recs, columns=["prov", "year", "month", "nominal"])

cpi = pd.read_csv(f"{DATA}/cpi_nacional.csv")
parts = cpi["indice_tiempo"].str.split("-", expand=True)
cpi["year"] = parts[0].astype(int)
cpi["month"] = parts[1].astype(int)
w = w.merge(cpi[["year", "month", "ipc_nivel_general_nacional"]],
            on=["year", "month"], how="left")
w["real"] = w.nominal / w.ipc_nivel_general_nacional * 100  # Dec-2016 pesos

rw = (w[w.year.isin([2023, 2024])]
      .groupby(["prov", "year"])["real"].mean().unstack())
rw.columns = ["w23", "w24"]
rw["gap"] = 1 - rw.w24 / rw.w23                      # real-wage erosion
natl = w[(w.prov == "Promedio Ponderado") & (w.year == 2024)]["real"].mean()
rw = rw.drop(index=[i for i in rw.index if "Promedio" in i])
rw["prem"] = rw.w24 / natl - 1                       # bargaining-power proxy

# ---- 2. province strike/absenteeism aggregates from Aprender principals ---
dirs = pd.read_csv(f"{DATA}/Aprender_2024_Directivos_Secundaria_Censal.csv",
                   sep=";", decimal=",", encoding="utf-8-sig",
                   usecols=["jurisdiccion", "ID", "ponder", "dp32f", "dp32h"],
                   low_memory=False)
for c in ["ponder", "dp32f", "dp32h"]:
    dirs[c] = pd.to_numeric(dirs[c], errors="coerce")
dirs = dirs.dropna(subset=["dp32f"]).drop_duplicates(subset=["ID"])
dirs["wgt"] = dirs["ponder"].fillna(1.0)

INDEC = {2: "Ciudad de Buenos Aires", 6: "Buenos Aires", 10: "Catamarca",
         14: "Córdoba", 18: "Corrientes", 22: "Chaco", 26: "Chubut",
         30: "Entre Ríos", 34: "Formosa", 38: "Jujuy", 42: "La Pampa",
         46: "La Rioja", 50: "Mendoza", 54: "Misiones", 58: "Neuquén",
         62: "Río Negro", 66: "Salta", 70: "San Juan", 74: "San Luis",
         78: "Santa Cruz", 82: "Santa Fe", 86: "Santiago del Estero",
         90: "Tucumán", 94: "Tierra del Fuego"}
dirs["prov"] = dirs["jurisdiccion"].astype(int).map(INDEC)

def wshare(g, col, thr):
    v = g.dropna(subset=[col])
    return np.average(v[col] >= thr, weights=v.wgt)

agg = dirs.groupby("prov").apply(
    lambda g: pd.Series({
        "abs_mg": wshare(g, "dp32f", 3),     # absenteeism moderate/grave
        "susp":   wshare(g, "dp32h", 2),     # any class-suspension problem
        "n_sch":  len(g)}))
d = rw.join(agg, how="inner").reset_index()
print(f"province panel: {len(d)} provinces")
print(d[["prov", "w24", "gap", "prem", "abs_mg", "susp", "n_sch"]]
      .sort_values("gap", ascending=False).to_string(index=False,
      float_format=lambda x: f"{x:.3f}"))

# ---- 3. estimate the strike equation (fractional logit, GLM binomial) -----
lines = ["NASH BARGAINING MODEL — province-level estimates (n=24)", ""]
X = sm.add_constant(d[["gap", "prem"]])
res_abs = sm.GLM(d["abs_mg"], X, family=sm.families.Binomial(),
                 freq_weights=d["n_sch"]).fit(cov_type="HC1")
res_susp = sm.GLM(d["susp"], X, family=sm.families.Binomial(),
                  freq_weights=d["n_sch"]).fit(cov_type="HC1")

for name, r in [("teacher absenteeism moderate/grave (dp32f>=3)", res_abs),
                ("class suspensions any problem (dp32h>=2)", res_susp)]:
    lines.append(f"outcome: {name}")
    for p in ["const", "gap", "prem"]:
        lines.append(f"   {p:<6} b={r.params[p]:>7.3f}  se={r.bse[p]:.3f}  "
                     f"p={r.pvalues[p]:.3g}")
    mu = r.fittedvalues
    lines.append(f"   pseudo-R2 (corr^2 fitted,actual) = "
                 f"{np.corrcoef(mu, r.model.endog)[0,1]**2:.3f}")
    # joint Wald: gap = prem = 0
    wt = r.wald_test(np.eye(3)[1:], scalar=True)
    lines.append(f"   joint H0 gap=prem=0: chi2={float(wt.statistic):.2f} "
                 f"p={float(wt.pvalue):.3g}")
    lines.append("")

# average marginal effect of gap on absenteeism
b = res_abs.params
mu = res_abs.fittedvalues
ame = (b["gap"] * mu * (1 - mu)).mean()
lines.append(f"AME of real-wage erosion on P(absenteeism mod/grave): "
             f"{ame:.3f} per 100% erosion -> {ame*0.10:.3f} per 10pp erosion")

# ---- 4. counterfactual: restore 2023 real wages (gap -> 0) ----------------
X0 = X.copy(); X0["gap"] = 0.0
cf = res_abs.predict(X0)
d["abs_hat"] = res_abs.predict(X)
d["abs_cf"] = cf
drop = np.average(d.abs_hat - d.abs_cf, weights=d.n_sch)
lines.append(f"\nCOUNTERFACTUAL restore 2023 real wage in every province:")
lines.append(f"  mean P(absenteeism moderate/grave): "
             f"{np.average(d.abs_hat, weights=d.n_sch):.3f} -> "
             f"{np.average(d.abs_cf, weights=d.n_sch):.3f}  "
             f"(-{drop*100:.1f} pp)")
worst = d.nlargest(5, "gap")[["prov", "gap", "abs_hat", "abs_cf"]]
lines.append("  five largest-erosion provinces:")
for _, r_ in worst.iterrows():
    lines.append(f"    {r_['prov']:<22} gap={r_['gap']:.2f}  "
                 f"{r_['abs_hat']:.3f} -> {r_['abs_cf']:.3f}")

# ---- 5. comparative statics of the structural model -----------------------
# teacher i strikes iff E[gain] = theta*gap - c + eps > 0, eps ~ logistic(0,s)
theta, s_ = 1.0, 0.25
lines.append("\nSTRUCTURAL COMPARATIVE STATICS  P(strike) = L((theta*gap - c)/s)")
lines.append("  strike cost c:      0.05   0.10   0.20   (share of daily wage)")
for gap in [0.0, 0.1, 0.2, 0.3]:
    row = [1/(1+np.exp(-(theta*gap - c)/s_)) for c in (0.05, 0.10, 0.20)]
    lines.append(f"  gap={gap:.1f}            " +
                 "  ".join(f"{v:.3f}" for v in row))
lines.append("  -> strike propensity rises with wage erosion, falls with the")
lines.append("     cost of striking (presentismo bonuses raise c: the Mendoza")
lines.append("     item aula cut absence ~19%->5%, consistent with a c shift).")

report = "\n".join(lines)
print("\n" + report)
with open(f"{OUT}/results_nash.txt", "w") as f:
    f.write(report + "\n")
d.to_csv(f"{OUT}/nash_province_panel.csv", index=False)
