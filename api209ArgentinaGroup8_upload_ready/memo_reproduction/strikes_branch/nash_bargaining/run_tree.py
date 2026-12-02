"""Solve the bargaining game tree for all 24 provinces with real data,
validate against observed strike days (Jaume-Willen 2005-14) and Aprender
2024 suspensions, and run policy counterfactuals.

Calibration: tau (strike days per conflict episode) is chosen so the
national mean of predicted strike days matches the JW 2005-14 mean;
R = 2 negotiation rounds/yr (reopeners in the inflationary era);
m = 0.5, s_g = 1.0 (government margin and per-day conflict cost, in
daily-wage units) are fixed and subjected to sensitivity checks.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse
from pathlib import Path
from scipy.stats import pearsonr, spearmanr

from game_tree import solve_tree

HERE = Path(__file__).parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

SURFACE, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GRID, BASELINE = "#e1e0d9", "#c3c2b7"
BLUE, AQUA, YELLOW, VIOLET = "#2a78d6", "#1baf7a", "#eda100", "#4a3aa7"
RED = "#e34948"
ORD = {"deterred": "#104281", "quiet": "#2a78d6",
       "screening": "#5598e7", "protest": "#86b6ef"}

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

df = pd.read_csv(HERE / "tree_inputs.csv")
R_ROUNDS = 2.0

# ------------------------------------------------- calibrate tau on 2005-14
def solve_era(df, era, tau, rounds=R_ROUNDS):
    res = []
    for _, r in df.iterrows():
        s = solve_tree(r[f"g_H_{era}"], r[f"g_L_{era}"], r[f"p_high_{era}"],
                       r["chi"], tau, rounds=rounds)
        res.append(s)
    return pd.DataFrame(res)

target = df["jw_days_0514"].mean()
taus = np.arange(2, 31)
errs = [abs(solve_era(df, "0514", t)["exp_strike_days"].mean() - target)
        for t in taus]
TAU = int(taus[int(np.argmin(errs))])

val = solve_era(df, "0514", TAU).add_suffix("_0514")
cur = solve_era(df, "cur", TAU).add_suffix("_cur")
res = pd.concat([df, val, cur], axis=1)

pear = pearsonr(res["exp_strike_days_0514"], res["jw_days_0514"])
spear = spearmanr(res["exp_strike_days_0514"], res["jw_days_0514"])
p_susp = pearsonr(res["P_strike_cur"], res["susp"])
s_prem = spearmanr(res["E_raise_cur"], res["prem"])

print(f"calibrated tau = {TAU} days/conflict, R = {R_ROUNDS} rounds/yr")
print(f"national mean predicted {res['exp_strike_days_0514'].mean():.1f} "
      f"vs observed {target:.1f} days/yr")
print(f"\nVALIDATION 2005-14: pred vs JW strike days  "
      f"r = {pear[0]:.2f} (p={pear[1]:.4f}), rho = {spear[0]:.2f} "
      f"(p={spear[1]:.4f})")
print(f"CURRENT ERA: P(strike) vs Aprender'24 suspensions  "
      f"r = {p_susp[0]:.2f} (p={p_susp[1]:.4f})")
print(f"CURRENT ERA: E[raise] vs observed wage premium     "
      f"rho = {s_prem[0]:.2f} (p={s_prem[1]:.4f})")
print("\nregimes (current era):")
print(res.groupby("regime_cur")["province"]
      .apply(lambda s: ", ".join(s)).to_string())

keep = ["province", "chi", "regime_0514", "beta_0514", "q_0514",
        "P_strike_0514", "exp_strike_days_0514", "jw_days_0514",
        "regime_cur", "P_strike_cur", "exp_strike_days_cur", "E_raise_cur",
        "susp", "prem"]
res[keep].round(3).to_csv(OUT / "results_tree.csv", index=False)

# --------------------------------------------------- fig 4: the tree itself
# Draw the SCREENING equilibrium — the interior case where the information
# friction is visible. Cordoba (current era) is a screening province.
ex = res[res["province"] == "Cordoba"].iloc[0]
gH, gL, pH = ex["g_H_cur"], ex["g_L_cur"], ex["p_high_cur"]
eq = solve_tree(gH, gL, pH, ex["chi"], TAU, rounds=R_ROUNDS)

fig, ax = plt.subplots(figsize=(11.0, 6.2))
ax.set_xlim(0, 11); ax.set_ylim(0.8, 10.3)
ax.axis("off")
ax.grid(False)
fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.02)
fig.suptitle("The wage negotiation as a game tree",
             fontsize=13, fontweight="bold", color=INK, x=0.03, y=0.97,
             ha="left")
fig.text(0.03, 0.915, f"Screening equilibrium, Córdoba calibration: the province "
         f"bluffs with prob β = {eq['beta']:.2f}, the union answers a stingy "
         f"offer with a strike with prob q = {eq['q']:.2f};", fontsize=9.5,
         color=INK2)
fig.text(0.03, 0.878, f"strike risk per negotiation round = "
         f"{eq['P_strike']:.2f}, τ = {TAU} days per conflict. Other regimes: "
         f"protest (11 prov.), quiet/deterred (strike threat dead).",
         fontsize=9.5, color=INK2)

def node(x, y, text, fc, w=2.0, h=0.95, tc="white", fs=8.4):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h,
                 boxstyle="round,pad=0.08", fc=fc, ec="none", zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold", zorder=4)

def edge(x0, y0, x1, y1, label="", off=(0, 0.2), color=BASELINE, lw=1.6):
    ax.plot([x0, x1], [y0, y1], color=color, lw=lw, zorder=1)
    if label:
        ax.text((x0+x1)/2 + off[0], (y0+y1)/2 + off[1], label, fontsize=8.2,
                color=INK2, ha="center", zorder=5)

pct = lambda g: f"{g*100:+.0f}%"

node(0.95, 5.0, "NATURE\nfiscal state", YELLOW, w=1.6)
node(3.05, 7.6, "Province\nHIGH capacity", AQUA, w=1.85)
node(3.05, 2.4, "Province\nLOW capacity", AQUA, w=1.85)
edge(1.7, 5.4, 2.2, 7.4, f"p = {pH:.2f}", off=(-0.15, 0.22))
edge(1.7, 4.6, 2.2, 2.6, f"1−p = {1-pH:.2f}", off=(-0.2, -0.45))

node(5.45, 9.2, f"honest offer\n{pct(gH)} real", AQUA, w=1.95)
node(5.45, 5.9, f"BLUFF: plead poverty\noffer {pct(gL)}", AQUA, w=2.25)
node(5.45, 2.4, f"offer {pct(gL)}\n(all it can pay)", AQUA, w=2.0)
edge(3.95, 7.95, 4.45, 9.05, f"1−β = {1-eq['beta']:.2f}", off=(-0.3, 0.25))
edge(3.95, 7.25, 4.3, 6.25, f"β = {eq['beta']:.2f}", off=(-0.45, 0.0))
edge(3.95, 2.4, 4.4, 2.4)

# information set: the union cannot tell a bluff from true poverty
ell = Ellipse((7.55, 4.15), 1.5, 5.2, fill=False, ls="--", lw=1.5,
              ec=VIOLET, zorder=2)
ax.add_patch(ell)
ax.text(7.55, 7.15, "UNION can't tell bluff\nfrom true poverty", fontsize=8.2,
        color=VIOLET, ha="center", fontweight="bold")
node(7.55, 5.9, "UNION", BLUE, w=1.1, h=0.78)
node(7.55, 2.4, "UNION", BLUE, w=1.1, h=0.78)
edge(6.6, 5.9, 7.0, 5.9)
edge(6.45, 2.4, 7.0, 2.4)

node(9.75, 9.2, f"accept → teach all year\nwage {pct(gH)} real", "#0ca30c",
     w=2.15, fs=8.2)
node(9.75, 6.8, f"STRIKE {TAU} days\n→ settle at {pct(gH)}", RED, w=2.0, fs=8.2)
node(9.75, 5.1, "accept the cut\n(bluff pays off)", "#52514e", w=2.0, fs=8.2)
node(9.75, 3.3, f"STRIKE {TAU} days\n→ settle at {pct(gL)}", RED, w=2.0, fs=8.2)
node(9.75, 1.6, f"accept {pct(gL)}", "#52514e", w=2.0, h=0.78, fs=8.2)
edge(6.45, 9.2, 8.65, 9.2)
edge(8.1, 6.1, 8.72, 6.75, f"q = {eq['q']:.2f}", off=(-0.1, 0.22))
edge(8.1, 5.7, 8.72, 5.2, f"1−q = {1-eq['q']:.2f}", off=(-0.28, -0.62))
edge(8.1, 2.6, 8.72, 3.2, f"q = {eq['q']:.2f}", off=(-0.1, 0.22))
edge(8.1, 2.2, 8.72, 1.7, f"1−q = {1-eq['q']:.2f}", off=(-0.28, -0.62))
fig.savefig(OUT / "fig4_game_tree.png", dpi=180)
plt.close(fig)

# --------------------------------------- fig 5: predicted vs observed days
fig, ax = plt.subplots(figsize=(8.2, 5.8))
fig.subplots_adjust(top=0.84, bottom=0.11)
for reg in ["deterred", "quiet", "screening", "protest"]:
    sub = res[res["regime_0514"] == reg]
    if len(sub) == 0:
        continue
    ax.scatter(sub["exp_strike_days_0514"], sub["jw_days_0514"], s=95,
               color=ORD[reg], label=f"{reg} (n={len(sub)})",
               edgecolors=SURFACE, linewidths=2, zorder=3)
lim = max(res["exp_strike_days_0514"].max(), res["jw_days_0514"].max()) + 3
ax.plot([0, lim], [0, lim], color=GRID, lw=1.2, zorder=1)
offsets = {"Neuquen": (-58, 4), "Santa Cruz": (-70, 0), "Chubut": (8, 2),
           "Mendoza": (9, -2), "San Luis": (9, -11), "CABA": (9, 7),
           "Buenos Aires": (8, 2), "Tucuman": (9, -4), "Formosa": (-20, -16),
           "Tierra del Fuego": (-105, -3)}
for _, r in res.iterrows():
    if r["province"] in offsets:
        ax.annotate(r["province"],
                    (r["exp_strike_days_0514"], r["jw_days_0514"]),
                    xytext=offsets[r["province"]], textcoords="offset points",
                    fontsize=8.5, color=INK2)
ax.set_xlabel("game-tree predicted strike days / yr (fiscal states 2005-14)")
ax.set_ylabel("observed strike days / yr (Jaume-Willén, 2005-14)")
ax.set_title("The tree against the data", loc="left", fontsize=12.5, pad=30)
ax.text(0, 1.045, f"Pearson r = {pear[0]:.2f}, Spearman ρ = {spear[0]:.2f} "
        f"(n = 24); 45° line = perfect prediction",
        transform=ax.transAxes, fontsize=9, color=INK2)
ax.legend(loc="lower right", title=None)
fig.savefig(OUT / "fig5_validation.png", dpi=180)
plt.close(fig)

# ------------------------------------------------ fig 6: counterfactuals
def counterfactual(row, era="cur"):
    base_args = dict(g_H=row[f"g_H_{era}"], g_L=row[f"g_L_{era}"],
                     p=row[f"p_high_{era}"], tau=TAU, rounds=R_ROUNDS)
    chi0 = row["chi"]
    chi_dock = 1.0 + 20 * row["pres"] - row["b"]          # full docking
    chi_aula = row["dock"] + 20 * 0.10 - row["b"]          # 10% presentismo
    out = {
        "baseline": solve_tree(chi=chi0, **base_args)["exp_strike_days"],
        "full docking": solve_tree(chi=chi_dock, **base_args)["exp_strike_days"],
        "ítem aula (10%)": solve_tree(chi=chi_aula, **base_args)["exp_strike_days"],
        # transparency: union observes the books -> screening strikes vanish,
        # protest strikes (vs genuinely broke provinces) remain
        "fiscal transparency": ((1 - row[f"p_high_{era}"]) * TAU * R_ROUNDS
                                if chi0 + row[f"g_L_{era}"] < 0 else 0.0),
    }
    return out

provs = ["Neuquen", "Buenos Aires", "Cordoba", "Mendoza"]
scen_names = ["baseline", "full docking", "ítem aula (10%)",
              "fiscal transparency"]
scen_cols = [BLUE, AQUA, YELLOW, VIOLET]
cf = {p: counterfactual(res[res["province"] == p].iloc[0]) for p in provs}

fig, ax = plt.subplots(figsize=(9.4, 5.4))
fig.subplots_adjust(top=0.78, bottom=0.11)
x = np.arange(len(provs))
wd = 0.19
for i, sc in enumerate(scen_names):
    vals = [cf[p][sc] for p in provs]
    bars = ax.bar(x + (i - 1.5) * wd, vals, wd, color=scen_cols[i], label=sc,
                  edgecolor=SURFACE, linewidth=1.5)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width()/2, v + 0.3, f"{v:.0f}",
                ha="center", fontsize=8, color=INK2)
ax.set_xticks(x, provs)
ax.set_ylabel("expected strike days / yr")
ax.set_title("The same statute clause does different things in different provinces",
             loc="left", fontsize=12.5, pad=46)
ax.text(0, 1.115, "Counterfactual strike days, current era. Attendance "
        "penalties deter conflict where finances are stable (Buenos Aires, "
        "Córdoba);", transform=ax.transAxes, fontsize=8.6, color=INK2)
ax.text(0, 1.06, "in volatile Neuquén they instead push bargaining into "
        "bluff-and-screen conflict. Transparency removes screening strikes "
        "only.", transform=ax.transAxes, fontsize=8.6, color=INK2)
ax.legend(loc="upper right", ncols=2)
ax.grid(axis="x", visible=False)
fig.savefig(OUT / "fig6_counterfactuals.png", dpi=180)
plt.close(fig)

print("\nwrote results_tree.csv + fig4, fig5, fig6 to", OUT)
