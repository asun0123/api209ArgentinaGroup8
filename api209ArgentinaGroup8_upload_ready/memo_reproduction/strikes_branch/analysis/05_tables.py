from pathlib import Path
import os

"""Standard regression tables: nested WLS score models (M1-M5) and the
province-level Nash bargaining GLMs."""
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

need = ["mpuntaje", "ponderM", "ID", "jurisdiccion", "NSE_puntaje", "madre_ed",
        "ap03", "repitencia", "sobreedad", "migracion", "ap14", "ap27",
        "sector", "ambito", "dp31", "dp32f", "dp32g", "dp32h", "dp32i",
        "dp32j", "dp32k", "dp32l", "dp32m", "dp32n"]
d = m.dropna(subset=need).copy()

SES   = "NSE_puntaje + C(madre_ed)"
STU   = "female + sex_x + repeated + overage + migrant + haschild + C(absences)"
STRUC = "private + urban + C(jurisdiccion)"
TT    = "dp32f + dp32g + dp32h + dp31"
RES   = "dp32l + dp32m + dp32n"
CLI   = "dp32i + dp32j + dp32k"

SPECS = {
    "M1": SES,
    "M2": f"{SES} + {STU}",
    "M3": f"{SES} + {STU} + {STRUC}",
    "M4": f"{SES} + {STU} + {STRUC} + {TT}",
    "M5": f"{SES} + {STU} + {STRUC} + {TT} + {RES} + {CLI}",
}

SHOW = [("dp32f", "Teacher absenteeism (1-4)"),
        ("dp32g", "Teacher lateness (1-4)"),
        ("dp32h", "Class suspensions (1-4)"),
        ("dp31",  "Daily hours (1-5)"),
        ("dp32l", "Infrastructure problems"),
        ("dp32m", "Lack of materials"),
        ("dp32n", "Teacher-training deficit"),
        ("NSE_puntaje", "SES index"),
        ("private", "Private school"),
        ("urban",  "Urban"),
        ("female", "Female"),
        ("repeated", "Repeated grade"),
        ("overage", "Overage"),
        ("haschild", "Has child")]

def stars(p):
    return "***" if p < .01 else "**" if p < .05 else "*" if p < .1 else ""

fits = {}
for name, rhs in SPECS.items():
    y, X = dmatrices(f"mpuntaje ~ {rhs}", d, return_type="dataframe")
    fits[name] = sm.WLS(y, X, weights=d.loc[X.index, "ponderM"].values).fit(
        cov_type="cluster", cov_kwds={"groups": d.loc[X.index, "ID"].values})

rows = []
for var, label in SHOW:
    brow, serow = [label], [""]
    for name in SPECS:
        r = fits[name]
        if var in r.params.index:
            brow.append(f"{r.params[var]:.2f}{stars(r.pvalues[var])}")
            serow.append(f"({r.bse[var]:.2f})")
        else:
            brow.append(""); serow.append("")
    rows.append(brow); rows.append(serow)

hdr = ["", *SPECS.keys()]
tbl = pd.DataFrame(rows, columns=hdr)
extra = pd.DataFrame([
    ["Mother-educ dummies", *["Y"]*5],
    ["Own-absence dummies", "", *["Y"]*4],
    ["Province FE", "", "", "Y", "Y", "Y"],
    ["N (students)", *[f"{int(fits[n].nobs):,}" for n in SPECS]],
    ["Schools (clusters)", *[f"{d['ID'].nunique():,}"]*5],
    ["R-squared", *[f"{fits[n].rsquared:.3f}" for n in SPECS]],
], columns=hdr)

out = "TABLE 1. Aprender 2024 math score (WLS, SE clustered by school)\n"
out += tbl.to_markdown(index=False) + "\n" + extra.to_markdown(index=False)
print(out)

# ---- Nash table -------------------------------------------------------------
p = pd.read_csv(f"{OUT}/nash_province_panel.csv")
X = sm.add_constant(p[["gap", "prem"]])
nash = {}
nash["Absenteeism\n(school-wtd)"] = sm.GLM(p["abs_mg"], X,
    family=sm.families.Binomial(), freq_weights=p["n_sch"]).fit(cov_type="HC1")
nash["Suspensions\n(school-wtd)"] = sm.GLM(p["susp"], X,
    family=sm.families.Binomial(), freq_weights=p["n_sch"]).fit(cov_type="HC1")
nash["Absenteeism\n(unwtd)"] = sm.GLM(p["abs_mg"], X,
    family=sm.families.Binomial()).fit(cov_type="HC1")
nash["Suspensions\n(unwtd)"] = sm.GLM(p["susp"], X,
    family=sm.families.Binomial()).fit(cov_type="HC1")

rows2 = []
for var, label in [("gap", "Real-wage erosion 23-24"),
                   ("prem", "Wage premium vs national"),
                   ("const", "Constant")]:
    brow, serow = [label], [""]
    for r in nash.values():
        brow.append(f"{r.params[var]:.3f}{stars(r.pvalues[var])}")
        serow.append(f"({r.bse[var]:.3f})")
    rows2.append(brow); rows2.append(serow)
hdr2 = ["", *nash.keys()]
tbl2 = pd.DataFrame(rows2, columns=hdr2)
extra2 = pd.DataFrame([["N (provinces)", *["24"]*4]], columns=hdr2)
out2 = ("\nTABLE 2. Nash branch: fractional logit, province level "
        "(HC1 robust SE)\n" + tbl2.to_markdown(index=False) + "\n"
        + extra2.to_markdown(index=False))
print(out2)
with open(f"{OUT}/tables.md", "w") as f:
    f.write(out + "\n" + out2 + "\n")
