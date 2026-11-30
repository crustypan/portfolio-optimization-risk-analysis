"""Portfolio construction and a self-financing closing-auction simulation."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize

from .data import ASSETS, CFG

STRATEGIES = ["Equal weight", "60/40", "Minimum variance", "Maximum Sharpe"]


def subsets(n):
    for size in range(1, n+1):
        yield from combinations(range(n), size)


def moments(returns, cash):
    return returns.mean().to_numpy()*252, returns.cov().to_numpy()*252, cash.mean()*252


def face_candidates(mu, cov, excess, target=None):
    """Enumerate stationary allocations on every face of the five-asset simplex."""
    n = len(mu)
    for face in subsets(n):
        ix = list(face)
        block = cov[np.ix_(ix, ix)]
        if target is not None:
            if len(ix)==1:
                if not np.isclose(mu[ix[0]],target,atol=1e-10,rtol=0):
                    continue
                weights = np.ones(1)
            else:
                constraints = np.stack([np.ones(len(ix)),mu[ix]])
                inv_c = np.linalg.solve(block,constraints.T)
                system = constraints@inv_c
                if np.linalg.cond(system)>1e13:
                    continue
                weights = inv_c@np.linalg.solve(system,[1,target])
        else:
            rhs = np.ones(len(ix)) if excess is None else excess[ix]
            raw = np.linalg.solve(block,rhs)
            if abs(raw.sum())<1e-14:
                continue
            weights = raw/raw.sum()
        if weights.min() >= -1e-9:
            candidate = np.zeros(n)
            candidate[ix] = np.maximum(weights,0)
            yield candidate/candidate.sum()


def estimate(returns, cash):
    mu, cov, rf = moments(returns,cash)
    excess = mu-rf
    variance = lambda w: float(w@cov@w)
    sharpe = lambda w: float(w@excess/np.sqrt(variance(w)))
    minimum = min(face_candidates(mu,cov,None),key=variance)
    maximum = max(face_candidates(mu,cov,excess),key=sharpe)
    weights = dict(zip(STRATEGIES,[np.array(CFG["benchmarks"]["EW"]),np.array(CFG["benchmarks"]["60/40"]),minimum,maximum]))
    diagnostics = {}
    for name,w in weights.items():
        err = max(abs(w.sum()-1),max(0.,-w.min()))
        if err>1e-8:
            raise ArithmeticError("Invalid allocation")
        diag = dict(method="fixed", status="ok", residual=err, fitted_vol=np.sqrt(variance(w)),
                    fitted_mean=w@mu, fitted_sharpe=sharpe(w), hhi=w@w, largest_weight=w.max(),
                    independent_objective_gap=0.)
        if name in STRATEGIES[2:]:
            objective = variance if name=="Minimum variance" else lambda x: -sharpe(x)
            independent = minimize(objective,weights["Equal weight"],bounds=[(0,1)]*len(w),
                                   constraints=[{"type":"eq","fun":lambda x: x.sum()-1}],method="SLSQP",
                                   options={"ftol":1e-12,"maxiter":500})
            gap = objective(w)-independent.fun
            if not independent.success or gap > 1e-7:
                raise ArithmeticError(f"{name}: independent check failed {independent.message}, gap {gap}")
            diag.update(method="all simplex faces; SLSQP cross-check",independent_objective_gap=gap)
        diagnostics[name] = diag
    return weights, diagnostics


def frontier(returns, cash):
    mu,cov,_ = moments(returns,cash)
    minimum=min(face_candidates(mu,cov,None),key=lambda w:w@cov@w)
    records=[]
    for target in np.linspace(minimum@mu,mu.max(),55):
        w=min(face_candidates(mu,cov,None,target=target),key=lambda x:x@cov@x)
        if abs(w@mu-target)>1e-8:
            raise ArithmeticError("Frontier target mismatch")
        records.append({"annual_mean":w@mu,"annual_vol":np.sqrt(w@cov@w)})
    return pd.DataFrame(records)


def signals(returns, rf, years):
    evaluation=returns.loc[slice(*CFG["oos"])]
    dates=evaluation.groupby(evaluation.index.to_period("Q")).head(1).index
    rows=[]
    for date in dates:
        history=returns.loc[(returns.index>=date-pd.DateOffset(years=years))&(returns.index<date)]
        if len(history)<240*years:
            raise ValueError("Incomplete estimation window")
        weights, diagnostics=estimate(history,rf.loc[history.index])
        next_session=returns.index[returns.index.get_loc(date)+1]
        for strategy,w in weights.items():
            rows.append(dict(date=date,strategy=strategy,first_observation=history.index[0],cutoff=history.index[-1],
                             first_new_return=next_session,observations=len(history),**dict(zip(ASSETS,w)),**diagnostics[strategy]))
    return pd.DataFrame(rows)


def execute(holdings, cash, weights, rate):
    capital=holdings.sum()+cash
    if rate:
        balance=lambda v: v+rate*np.abs(weights*v-holdings).sum()-capital
        after=brentq(balance,0,capital,xtol=1e-10)
    else:
        after=capital
    new=weights*after
    trade=new-holdings
    buys=trade.clip(min=0).sum()
    sells=(-trade).clip(min=0).sum()
    fee=rate*(buys+sells)
    if abs(cash+sells-buys-fee)>1e-7:
        raise ArithmeticError("Unbalanced reallocation")
    return new,buys,sells,fee


def simulate(returns, schedule, rate_bp, strategy):
    orders=schedule.loc[schedule.strategy.eq(strategy)].set_index("date")
    holdings=np.zeros(len(ASSETS))
    cash=CFG["initial_usd"]
    daily, trades=[],[]
    for date, value in returns.loc[slice(*CFG["oos"])].iterrows():
        prior=holdings.sum()+cash
        pnl=holdings*value.to_numpy()
        holdings=holdings+pnl
        pre_nav=holdings.sum()+cash
        buys=sells=fee=0.
        if date in orders.index:
            target=orders.loc[date,ASSETS].to_numpy(dtype=float)
            before=holdings/pre_nav
            holdings,buys,sells,fee=execute(holdings,cash,target,rate_bp/10000)
            trades.append(dict(date=date,strategy=strategy,before_nav=pre_nav,after_nav=holdings.sum(),
                               buy_usd=buys,sell_usd=sells,fee_usd=fee,turnover=(buys+sells)/(2*pre_nav),
                               **{f"before_{s}":w for s,w in zip(ASSETS,before)},**dict(zip(ASSETS,target))))
            cash=0.
        nav=holdings.sum()+cash
        if abs(nav-(prior+pnl.sum()-fee))>1e-7:
            raise ArithmeticError("Daily ledger mismatch")
        daily.append(dict(date=date,prior_nav=prior,nav=nav,ret=nav/prior-1,fee=fee,
                          **{f"pnl_{s}":v for s,v in zip(ASSETS,pnl)},**{f"end_{s}":v for s,v in zip(ASSETS,holdings)}))
    return pd.DataFrame(daily).set_index("date"),pd.DataFrame(trades)

