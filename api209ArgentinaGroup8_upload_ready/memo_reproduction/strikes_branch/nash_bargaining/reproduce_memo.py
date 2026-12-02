"""Reproduce the memo's fit checks, volatility regression and episode scenarios.

Requires numpy and pandas only. Run from any directory. Inputs are frozen
province-year aggregates, not student or teacher records. The full raw-data
pipeline remains in build_tree_inputs.py, estimate_structural.py and
test_distrust.py. This runner reproduces T3 using the same OLS/HC1 equations.
"""
from pathlib import Path
import math
import json
import numpy as np
import pandas as pd
from game_tree import solve_tree

HERE = Path(__file__).resolve().parent
OUT = HERE / 'output'
OUT.mkdir(exist_ok=True)
inputs = pd.read_csv(HERE / 'tree_inputs.csv')
panel = pd.read_csv(HERE / 'data/volatility_province_year_inputs.csv')
episodes = pd.read_csv(HERE / 'data/strike_episode_province_year_inputs.csv')
assert len(inputs) == 24 and len(panel) == 216
assert panel.groupby(['province', 'year']).size().max() == 1
assert episodes.groupby(['province', 'year']).size().max() == 1

# A common tau is calibrated to the historical national mean; this does not
# make the provincial ranking held-out or causal evidence.
def historical(tau, common_chi=None):
    return np.array([solve_tree(r.g_H_0514, r.g_L_0514, r.p_high_0514,
        r.chi if common_chi is None else common_chi, tau, rounds=2)['exp_strike_days']
        for r in inputs.itertuples()])
target = inputs.jw_days_0514.to_numpy()
tau = min(range(2,31), key=lambda t: abs(historical(t).mean()-target.mean()))
r_original = float(np.corrcoef(historical(tau), target)[0,1])
r_common = float(np.corrcoef(historical(tau, inputs.chi.median()), target)[0,1])
assert tau == 15 and abs(r_original-.72)<.01 and abs(r_common-.61)<.01

# T3 from test_distrust.py: standardized province means, HC1 covariance,
# and asymptotic normal p-values (statsmodels default with cov_type='HC1').
cs = panel.groupby('province').agg(days=('days','mean'),
    vol=('rel_g','std'), lev=('rel_g','mean')).reset_index()
for c in ['days','vol','lev']:
    cs[c+'_z'] = (cs[c]-cs[c].mean())/cs[c].std()
X = np.column_stack([np.ones(len(cs)),cs.vol_z,cs.lev_z])
y = cs.days_z.to_numpy()
bread = np.linalg.inv(X.T@X)
beta = bread@X.T@y
residual = y-X@beta
cov = len(y)/(len(y)-X.shape[1])*bread@(X.T@(X*residual[:,None]**2))@bread
se = np.sqrt(np.diag(cov))
pvalues = [math.erfc(abs(b/s)/math.sqrt(2)) for b,s in zip(beta,se)]
regression = pd.DataFrame({'term':['Intercept','Revenue_growth_volatility','Mean_relative_revenue_growth'],
    'coefficient':beta,'HC1_se':se,'p_value':pvalues})
regression.to_csv(OUT/'memo_volatility_HC1.csv',index=False)
assert abs(beta[1]-.5297436)<1e-6 and abs(pvalues[1]-.00619)<1e-5

# Episode rule: sum provincial days / sum episodes, excluding national strikes.
# Round to 4.25 before conversion to match the final fact sheet and V4 deck.
duration = float(episodes.days.sum()/episodes.episodes.sum())
d_used = round(duration,2)
assert len(episodes)==768 and episodes.episodes.sum()==1322
rows=[]
for province in ['Buenos Aires','Cordoba','Neuquen']:
    r=inputs[inputs.province==province].iloc[0]
    args=dict(g_H=r.g_H_cur,g_L=r.g_L_cur,p=r.p_high_cur,tau=tau,rounds=2)
    base=solve_tree(chi=r.chi,**args)
    chi_pay=r.dock-r.b+22*.10/d_used
    pay=solve_tree(chi=chi_pay,**args)
    original_pay=solve_tree(chi=r.dock-r.b+20*.10,**args)
    open_days=(1-r.p_high_cur)*tau*2 if r.chi+r.g_L_cur<0 else 0
    both_days=(1-r.p_high_cur)*tau*2 if chi_pay+r.g_L_cur<0 else 0
    rows.append(dict(province=province,Base=base['exp_strike_days'],
        Pay=pay['exp_strike_days'],Open=open_days,Both=both_days,
        Original_Pay=original_pay['exp_strike_days'],Pay_regime=pay['regime']))
scenarios=pd.DataFrame(rows)
scenarios.to_csv(OUT/'memo_episode_based_scenarios.csv',index=False)
assert np.allclose(scenarios.Pay,[8.341901839,0,5.902047015],atol=1e-8)
summary=dict(calibrated_tau=tau,rounds_per_year=2,Pearson_r=r_original,
    common_cost_Pearson_r=r_common,volatility_beta=float(beta[1]),
    volatility_HC1_p=pvalues[1],mean_relative_growth_p=pvalues[2],
    episode_days_total=float(episodes.days.sum()),episode_count=int(episodes.episodes.sum()),
    pooled_episode_days=duration,episode_days_used=d_used,
    interpretation='Conditional simulations and auxiliary mechanism evidence, not causal or held-out policy effects.')
(OUT/'memo_reproduction_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
print(scenarios.round(3).to_string(index=False))
