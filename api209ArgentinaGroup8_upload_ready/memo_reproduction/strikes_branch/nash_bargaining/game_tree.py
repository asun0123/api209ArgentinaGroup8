"""Bargaining as an explicit game tree, solved by backward induction (PBE).

TREE (one negotiation round)
----------------------------
0. NATURE draws provincial fiscal capacity: High (prob p) or Low (1-p).
   The raise the province can afford: g_H in the High state, g_L (<=0,
   a real cut) in the Low state. The union knows p but not the draw.
1. GOVERNMENT (knows its state) offers a raise:
     - Low type: offers g_L (its Nash wage; offering more is dominated).
     - High type: offers g_H ("honest") or g_L ("bluff" - plead poverty).
2. UNION sees the offer.
     - Offer g_H -> accept, teach all T days.
     - Offer g_L -> accept, or STRIKE tau days. A strike day pays the
       teacher 1 - chi (chi = docked pay + lost attendance bonus - informal
       earnings) and reveals the true state; settlement at the true Nash
       raise for the remaining T - tau days.
3. Payoffs (daily-wage units, school year T days):
     Union accept offer g:            T * (1 + g)
     Union strike vs true state v:    tau*(1 - chi) + (T - tau)*(1 + g_v)
     Gov(High) honest:                T * (v_H - (1+g_H))   [margin m]
     Gov strike day: loses m + s_g    (instruction value + political cost)

EQUILIBRIUM (perfect Bayesian) comes in four regimes:

  DETERRED   chi so high the union never strikes even vs a sure bluff
             (D_H <= 0). High type always bluffs; wages erode; no strikes.
  QUIET      striking could pay vs a sure High, but the prior p is too low
             for beliefs ever to justify it (mu* >= p). Same observables as
             DETERRED: bluffing, no strikes, erosion.
  SCREENING  interior mixed equilibrium: High bluffs with prob beta*, union
             answers a stingy offer with a strike with prob q*. Strikes
             occur on the equilibrium path as an information device.
  PROTEST    chi + g_L < 0: striking beats working at the cut wage even
             against a province KNOWN to be broke (delay/expressive value).
             The union strikes after every stingy offer; the High type
             never dares bluff; all strikes are against true Low states.

where  D_v  = gain from striking vs type v instead of accepting g_L
       D_H  = T*(g_H - g_L) - tau*(chi + g_H)
       D_L  = -tau*(chi + g_L)
       mu*  = -D_L / (D_H - D_L)          belief making the union indifferent
       beta*= mu*(1-p) / (p*(1-mu*))      Bayes-consistent bluff rate
       q*   = T*Delta / (T*Delta + tau*(m + s_g))   makes High indifferent
"""

T_DAYS = 185


def solve_tree(g_H, g_L, p, chi, tau, m=0.5, s_g=1.0, rounds=1.0, T=T_DAYS):
    delta = g_H - g_L
    D_H = T * delta - tau * (chi + g_H)
    D_L = -tau * (chi + g_L)

    out = dict(D_H=D_H, D_L=D_L, beta=0.0, q=0.0, mu=0.0)
    if D_H <= 0:                                   # union fully deterred
        out.update(regime="deterred", beta=1.0, P_stingy=1.0, P_strike=0.0,
                   E_raise=g_L)
    elif D_L >= 0:                                 # protest equilibrium
        out.update(regime="protest", beta=0.0, q=1.0, P_stingy=1.0 - p,
                   P_strike=1.0 - p, E_raise=p * g_H + (1 - p) * g_L)
    else:                                          # screening candidates
        mu_star = -D_L / (D_H - D_L)
        if mu_star >= p:                           # beliefs can't get there
            out.update(regime="quiet", beta=1.0, mu=mu_star, P_stingy=1.0,
                       P_strike=0.0, E_raise=g_L)
        else:
            beta = mu_star * (1 - p) / (p * (1 - mu_star))
            q = T * delta / (T * delta + tau * (m + s_g))
            P_stingy = p * beta + (1 - p)
            P_strike = P_stingy * q
            raise_given_H = beta * (q * g_H + (1 - q) * g_L) + (1 - beta) * g_H
            out.update(regime="screening", beta=beta, q=q, mu=mu_star,
                       P_stingy=P_stingy, P_strike=P_strike,
                       E_raise=p * raise_given_H + (1 - p) * g_L)
    out["exp_strike_days"] = out["P_strike"] * tau * rounds
    return out
