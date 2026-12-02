"""Run the Nash bargaining model on the 24 provinces, produce the results
table, comparative statics, and figures.

INPUTS ARE ILLUSTRATIVE PLACEHOLDERS (see README.md, section "Data wishlist")
calibrated to reproduce stylized facts from Memo 2 and the literature:
  - national average ~7-10 strike days/yr (Jaume & Willen 2019: 88 days over
    primary school, 1983-2014)
  - Mendoza-style presentismo (item aula) pushes average-day absence to ~5%
  - militant no-docking provinces reach ~20-25% average-day absence
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

from model import solve_province, SCHOOL_DAYS

HERE = Path(__file__).parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- palette ---
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
BLUE = "#2a78d6"     # categorical slot 1
AQUA = "#1baf7a"     # categorical slot 2
YELLOW = "#eda100"   # categorical slot 3
ORD_LIGHT, ORD_MID, ORD_DARK = "#86b6ef", "#2a78d6", "#104281"  # ordinal ramp

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE, "font.family": "DejaVu Sans",
    "axes.edgecolor": BASELINE, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.labelsize": 9.5, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "legend.frameon": False, "legend.fontsize": 9,
})

# ------------------------------------------------------------ solve panel ---
df = pd.read_csv(HERE / "province_inputs.csv")
res = pd.DataFrame([solve_province(r) for _, r in df.iterrows()])
res = pd.concat([df, res.round(3)], axis=1).copy()
res.to_csv(OUT / "results.csv", index=False)

cols = ["province", "w0", "w_star", "grievance_gap_pct", "p_strike", "tau",
        "strike_days", "adherence", "strike_absence_days", "licencia_days",
        "total_lost_days", "avg_day_absence_pct", "anchor_militancy"]
print(res[cols].to_string(index=False))

print("\n--- validation: model vs qualitative militancy anchor ---")
val = (res.groupby("anchor_militancy")[
        ["strike_days", "strike_absence_days", "licencia_days",
         "avg_day_absence_pct"]]
       .mean().round(1).reindex(["high", "medium", "low"]))
print(val)
nat = res[["strike_days", "total_lost_days", "avg_day_absence_pct"]].mean()
print(f"\nNational means: strike days {nat.strike_days:.1f}, "
      f"lost days {nat.total_lost_days:.1f}, "
      f"avg-day absence {nat.avg_day_absence_pct:.1f}%")

# -------------------------------------------- fig 1: comparative statics ----
BASE = dict(w0=0.95, mu_v=1.30, sigma_v=0.30, beta=0.60, c_g=0.35, b=0.40,
            dock=0.40, pres=0.0, leave_gen=0.60, rounds=1.0)

def sweep(param, values, **overrides):
    out = []
    for v in values:
        row = {**BASE, **overrides, param: v}
        out.append(solve_province(row)["strike_absence_days"])
    return np.array(out)

fig, axes = plt.subplots(2, 2, figsize=(9.6, 7.0))
fig.subplots_adjust(hspace=0.5, wspace=0.32, top=0.85, bottom=0.09,
                    left=0.08, right=0.97)
fig.suptitle("What moves predicted strike days?",
             fontsize=13, fontweight="bold", color=INK, x=0.08, y=0.965,
             ha="left")
fig.text(0.08, 0.915, "Comparative statics around a median province: expected "
         "strike-absence days per 185-day school year (illustrative calibration)",
         fontsize=9, color=INK2)

# (a) real wage vs grievance
ax = axes[0, 0]
xs = np.linspace(0.70, 1.40, 60)
ax.plot(xs, sweep("w0", xs), color=BLUE, lw=2)
ax.set_title("a. Higher real wage, fewer strikes", loc="left")
ax.set_xlabel("current real wage / outside-option wage")

# (b) strike-day pay penalty
ax = axes[0, 1]
xs = np.linspace(0.0, 1.0, 60)
y0 = sweep("dock", xs)
y1 = sweep("dock", xs, pres=0.10)
ax.plot(xs, y0, color=BLUE, lw=2)
ax.plot(xs, y1, color=AQUA, lw=2)
ax.text(0.02, y0[0] - 1.1, "no attendance bonus", fontsize=8.5, color=BLUE,
        fontweight="bold")
ax.text(0.45, y1[30] + 0.45, "with 10% presentismo (item aula)", fontsize=8.5,
        color=AQUA, fontweight="bold")
ax.set_title("b. Docking strike-day pay", loc="left")
ax.set_xlabel("share of a strike day's pay docked")

# (c) uncertainty (inflation / fiscal volatility)
ax = axes[1, 0]
xs = np.linspace(0.10, 0.60, 60)
ax.plot(xs, sweep("sigma_v", xs), color=BLUE, lw=2)
ax.set_title("c. Uncertainty breeds strikes", loc="left")
ax.set_xlabel("union's uncertainty about provincial capacity (sigma)")

# (d) outside value of a strike day
ax = axes[1, 1]
xs = np.linspace(0.20, 0.60, 60)
ax.plot(xs, sweep("b", xs), color=BLUE, lw=2)
ax.set_title("d. Earnings during a strike day", loc="left")
ax.set_xlabel("strike-day earnings / daily wage")

for ax in axes.flat:
    ax.set_ylabel("strike days / yr")
fig.savefig(OUT / "fig1_comparative_statics.png", dpi=180)
plt.close(fig)

# ------------------------- fig 2: predicted strikes vs grievance gap --------
def penalty_bucket(row):
    pen = row["dock"] + row["pres"] * 20
    if pen >= 0.9:
        return 2
    if pen >= 0.45:
        return 1
    return 0

res["bucket"] = res.apply(penalty_bucket, axis=1)
bucket_colors = {0: ORD_LIGHT, 1: ORD_MID, 2: ORD_DARK}
bucket_names = {0: "weak/no docking", 1: "partial docking",
                2: "full docking / presentismo"}

fig, ax = plt.subplots(figsize=(8.2, 5.6))
fig.subplots_adjust(top=0.84, bottom=0.11)
for bkt in (0, 1, 2):
    sub = res[res["bucket"] == bkt]
    ax.scatter(sub["grievance_gap_pct"], sub["strike_absence_days"],
               s=95, color=bucket_colors[bkt], label=bucket_names[bkt],
               edgecolors=SURFACE, linewidths=2, zorder=3)
label_offsets = {"Mendoza": (10, -3), "Neuquen": (-14, 9),
                 "Santa Cruz": (8, 5), "Entre Rios": (8, 4),
                 "CABA": (8, 4), "San Luis": (10, 4),
                 "Buenos Aires": (-20, 9), "Tierra del Fuego": (8, -11),
                 "Formosa": (10, 10), "Cordoba": (9, -3)}
for _, r in res.iterrows():
    if r["province"] in label_offsets:
        dx, dy = label_offsets[r["province"]]
        ax.annotate(r["province"],
                    (r["grievance_gap_pct"], r["strike_absence_days"]),
                    xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color=INK2)
ax.set_xlabel("wage grievance gap: (Nash benchmark wage − actual wage) / actual, %")
ax.set_ylabel("predicted strike-absence days / yr")
ax.set_title("Strikes rise with the wage grievance gap — unless striking is costly",
             loc="left", fontsize=12.5, pad=28)
ax.text(0, 1.045, "Model prediction per province; color = statutory cost of a strike day "
        "(illustrative inputs)", transform=ax.transAxes, fontsize=9, color=INK2)
ax.legend(loc="upper left", title=None)
fig.savefig(OUT / "fig2_grievance_scatter.png", dpi=180)
plt.close(fig)

# ----------------------------- fig 3: decomposition of lost days ------------
srt = res.sort_values("total_lost_days", ascending=True)
fig, ax = plt.subplots(figsize=(8.4, 7.4))
fig.subplots_adjust(left=0.22, top=0.88, bottom=0.08)
y = np.arange(len(srt))
ax.barh(y, srt["strike_absence_days"], height=0.62, color=BLUE,
        edgecolor=SURFACE, linewidth=1.5, label="strike absence")
ax.barh(y, srt["licencia_days"], left=srt["strike_absence_days"], height=0.62,
        color=AQUA, edgecolor=SURFACE, linewidth=1.5,
        label="individual leave (licencias)")
for i, (_, r) in enumerate(srt.iterrows()):
    ax.text(r["total_lost_days"] + 0.6, i,
            f"{r['avg_day_absence_pct']:.0f}%", va="center", fontsize=8,
            color=INK2)
ax.set_yticks(y, srt["province"], fontsize=8.5)
ax.set_xlabel("predicted teacher-days lost per 185-day school year")
ax.set_title("Where class time goes: strikes vs individual absence",
             loc="left", fontsize=12.5, pad=42)
ax.text(0, 1.022, "Model-predicted days lost per teacher-year; % = average-day absence rate "
        "(illustrative inputs)", transform=ax.transAxes, fontsize=9, color=INK2)
ax.legend(loc="lower right")
ax.grid(axis="y", visible=False)
fig.savefig(OUT / "fig3_lost_days.png", dpi=180)
plt.close(fig)

print("\nFigures and results written to", OUT)
