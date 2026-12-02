"""Build the game-tree input panel from the uploaded real datasets.

Sources
-------
- serie_aif-apnf-2025.xlsx  (Sec. Hacienda): provincial INGRESOS CORRIENTES
  2005-2025, nominal. Fiscal state = province's revenue growth RELATIVE to the
  national consolidated growth (differences out inflation).
- data/jw2019/*.dta (Jaume & Willen 2019 openICPSR): teacher strike days by
  province-year 1983-2014 -> validation outcome (mean 2005-2014).
- analysis/nash_province_panel.csv (other fork): CGECSE real wages 2023/24,
  Aprender 2024 principal-reported absenteeism (dp32f) and suspensions (dp32h).
- province_inputs.csv: dock / pres / b flags (STATUTE-CODING PLACEHOLDERS,
  to be replaced by the Task 1 coding when available).
"""

import pandas as pd
import numpy as np
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent

# canonical ASCII names (match province_inputs.csv)
AIF_MAP = {
    "Ciudad": "CABA", "Santiago del  Estero": "Santiago del Estero",
    "Córdoba": "Cordoba", "Entre Ríos": "Entre Rios", "Neuquén": "Neuquen",
    "Río Negro": "Rio Negro", "Tucumán": "Tucuman",
}
JW_MAP = {
    "Ciudad BsAs": "CABA", "Sgo del Estero": "Santiago del Estero",
    "T. del Fuego": "Tierra del Fuego",
}
FORK_MAP = {
    "Ciudad de Buenos Aires": "CABA", "Córdoba": "Cordoba",
    "Entre Ríos": "Entre Rios", "Neuquén": "Neuquen",
    "Río Negro": "Rio Negro", "Tucumán": "Tucuman",
}

REV_ROW = "I. INGRESOS CORRIENTES"


def revenues(sheet_df):
    """Extract year -> nominal current revenues from one AIF sheet."""
    years = sheet_df.iloc[8, 1:].tolist()
    concepts = sheet_df.iloc[:, 0].astype(str).str.strip()
    idx = concepts[concepts == REV_ROW].index
    vals = sheet_df.iloc[idx[0], 1:].tolist()
    out = {}
    for y, v in zip(years, vals):
        try:
            out[int(float(y))] = float(v)
        except (TypeError, ValueError):
            pass
    return pd.Series(out)


def fiscal_states(window):
    """p, g_H, g_L per province from AIF relative revenue growth in window."""
    xl = pd.ExcelFile(ROOT / "serie_aif-apnf-2025.xlsx")
    nat = revenues(xl.parse("Consolidado", header=None))
    nat_g = nat.pct_change()
    rows = []
    for sh in xl.sheet_names:
        if sh == "Consolidado":
            continue
        rev = revenues(xl.parse(sh, header=None))
        rel = (rev.pct_change() - nat_g).dropna()
        rel = rel[(rel.index >= window[0]) & (rel.index <= window[1])]
        rel = rel.clip(-0.5, 0.5)            # one-off reporting jumps
        hi, lo = rel[rel > 0], rel[rel <= 0]
        rows.append({
            "province": AIF_MAP.get(sh, sh),
            "p_high": len(hi) / len(rel),
            "g_H": hi.mean() if len(hi) else 0.02,
            "g_L": lo.mean() if len(lo) else -0.02,
            "rel_growth_sd": rel.std(),
        })
    return pd.DataFrame(rows)


def main():
    # fiscal states for the validation era and for today
    fs_0514 = fiscal_states((2005, 2014)).add_suffix("_0514")
    fs_0514 = fs_0514.rename(columns={"province_0514": "province"})
    fs_cur = fiscal_states((2015, 2025)).add_suffix("_cur")
    fs_cur = fs_cur.rename(columns={"province_cur": "province"})

    # JW observed strike days, mean 2005-2014
    tw = pd.read_stata(ROOT / "data/jw2019/Teacher_wages_and_strikes.dta")
    tw = tw[tw.province != "National Strikes"].copy()
    tw["province"] = tw.province.replace(JW_MAP)
    jw = (tw[tw.year >= 2005].groupby("province")["days_teacher_strike"]
          .mean().rename("jw_days_0514").reset_index())
    jw_all = (tw.groupby("province")["days_teacher_strike"]
              .mean().rename("jw_days_8314").reset_index())

    # other fork: wages 2023/24 + Aprender 2024 outcomes
    fork = pd.read_csv(ROOT / "analysis/nash_province_panel.csv")
    fork["province"] = fork["prov"].replace(FORK_MAP)
    fork = fork[["province", "gap", "prem", "abs_mg", "susp"]]

    # statute-cost placeholders from the illustrative file
    flags = pd.read_csv(HERE / "province_inputs.csv")
    flags = flags[["province", "dock", "pres", "b", "leave_gen"]]

    df = (fs_0514.merge(fs_cur, on="province")
          .merge(jw, on="province").merge(jw_all, on="province")
          .merge(fork, on="province").merge(flags, on="province"))
    assert len(df) == 24, f"merge lost provinces: {len(df)}"
    df["chi"] = df["dock"] + 20 * df["pres"] - df["b"]
    df.round(4).to_csv(HERE / "tree_inputs.csv", index=False)
    print(df.round(3).to_string(index=False))
    print("\nwrote tree_inputs.csv,", len(df), "provinces")


if __name__ == "__main__":
    main()
