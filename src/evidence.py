"""Evaluation metrics, realized stress attribution and paired uncertainty."""
import numpy as np
import pandas as pd

from .data import ASSETS, CFG
from .portfolio import STRATEGIES, signals, simulate, frontier


def drawdown(nav, capital):
    return nav/np.maximum(nav.cummax(),capital)-1


def sharpe(returns, rf):
    excess=returns-rf
    return excess.mean()/excess.std(ddof=1)*np.sqrt(CFG["sessions_per_year"])


def summary(ledger,trades,rf,years):
    ret=ledger.ret
    loss=-ret
    var=loss.quantile(.95,interpolation="linear")
    return dict(CAGR=(ledger.nav.iloc[-1]/CFG["initial_usd"])**(1/years)-1,
                volatility=ret.std()*np.sqrt(252),sharpe=sharpe(ret,rf.loc[ret.index]),
                max_drawdown=drawdown(ledger.nav,CFG["initial_usd"]).min(),VaR_95=var,ES_95=loss[loss>=var].mean(),
                turnover_pa=trades.turnover.sum()/years,total_fees_usd=ledger.fee.sum(),ending_nav=ledger.nav.iloc[-1])


def stress_tests(ledgers,returns):
    records=[]
    for period,(start,end) in CFG["stress"].items():
        sub=returns.loc[start:end]
        for name,ledger in ledgers.items():
            cut=ledger.loc[start:end]
            opening=cut.prior_nav.iloc[0]
            net=cut.nav.iloc[-1]/opening-1
            attribution={s:cut[f"pnl_{s}"].sum()/opening for s in ASSETS}
            fee=-cut.fee.sum()/opening
            if abs(net-sum(attribution.values())-fee)>1e-9:
                raise ArithmeticError("Stress attribution does not add to net performance")
            records.append(dict(period=period,strategy=name,sessions=len(cut),net_return=net,
                                window_drawdown=drawdown(cut.nav,opening).min(),
                                full_peak_drawdown=drawdown(ledger.nav,CFG["initial_usd"]).loc[start:end].min(),
                                SPY_AGG=sub.SPY.corr(sub.AGG),SPY_TLT=sub.SPY.corr(sub.TLT),
                                **attribution,fee_contribution=fee))
    return pd.DataFrame(records)


def paired_intervals(net, rf):
    spec=CFG["bootstrap"]
    rng=np.random.default_rng(spec["seed"])
    x=net[STRATEGIES].to_numpy()
    cash=rf.loc[net.index].to_numpy()
    observed=sharpe(net, np.tile(cash[:,None],(1,len(STRATEGIES))))
    n=len(net)
    block=spec["block_sessions"]
    boot=np.empty((spec["draws"],len(STRATEGIES)))
    for i in range(len(boot)):
        starts=rng.integers(0,n,size=int(np.ceil(n/block)))
        idx=((starts[:,None]+np.arange(block))%n).ravel()[:n]
        excess=x[idx]-cash[idx,None]
        boot[i]=np.sqrt(252)*excess.mean(axis=0)/excess.std(axis=0,ddof=1)
    result=[]
    for a in (2,3):
        for b in (0,1):
            lower,upper=np.percentile(boot[:,a]-boot[:,b],spec["percentiles"])
            result.append(dict(optimized=STRATEGIES[a],benchmark=STRATEGIES[b],difference=observed.iloc[a]-observed.iloc[b],
                               lower95=lower,upper95=upper))
    return pd.DataFrame(result)


def analyze(level,r,rf):
    cash=rf.rf
    start=r.loc[slice(*CFG["oos"])].index[0]
    base=level.index[level.index.get_loc(start)-1]
    elapsed=(r.index[-1]-base).days/365.25
    summaries, dags, all_orders, audits=[],{}, {},{}
    for years in CFG["lookback_grid"]:
        orders=signals(r,cash,years)
        all_orders[years]=orders
        for cost in CFG["cost_grid_bp"]:
            for strategy in STRATEGIES:
                ledger,trades=simulate(r,orders,cost,strategy)
                vals=summary(ledger,trades,cash,elapsed)
                summaries.append(dict(years=years,fee_bp=cost,strategy=strategy,**vals))
                if years==CFG["lookback_years"] and cost in (0,CFG["fees_bp"]):
                    dags[cost,strategy]=ledger
                    audits[cost,strategy]=trades
    grid=pd.DataFrame(summaries)
    main=grid.query("years==3 and fee_bp==5").drop(columns=["years","fee_bp"]).copy()
    net={s:dags[5,s] for s in STRATEGIES}
    growth=pd.DataFrame({s:d.nav for s,d in net.items()})
    growth.loc[base]=CFG["initial_usd"]
    growth=growth.sort_index()
    weights=all_orders[3]
    trades=pd.concat([audits[5,s] for s in STRATEGIES],ignore_index=True)
    dailies=pd.concat([net[s].assign(strategy=s,gross_return=dags[0,s].ret,gross_nav=dags[0,s].nav) for s in STRATEGIES]).rename_axis("date").reset_index()
    full_cov=r.cov()*252
    w=np.repeat(.2,len(ASSETS))
    component=w*(full_cov.to_numpy()@w)
    diag=w*w*np.diag(full_cov)
    risk=pd.DataFrame(dict(asset=ASSETS,variance_diagonal=diag,covariance_with_others=component-diag,
                           share_of_total=component/component.sum()))
    first=r.loc[weights.first_observation.min():weights.cutoff.min()]
    fitted=frontier(first,cash.loc[first.index])
    corr=r.corr()
    rolling=pd.DataFrame({s:r.SPY.rolling(63).corr(r[s]) for s in ("AGG","TLT")})
    asset_stats=pd.DataFrame({"volatility":r.std()*np.sqrt(252),"total_return":level.iloc[-1]/level.iloc[0]-1,
                              "max_abs_date":r.abs().idxmax(),"return_on_max_abs_date":[r[s].loc[r[s].abs().idxmax()] for s in ASSETS]})
    metrics=grid.pivot(index=["years","fee_bp"],columns="strategy",values="sharpe")
    sensitivities=[]
    for (years,cost),row in metrics.iterrows():
        for opt in STRATEGIES[2:]:
            for bench in STRATEGIES[:2]:
                sensitivities.append(dict(years=years,fee_bp=cost,optimized=opt,benchmark=bench,difference=row[opt]-row[bench]))
    tables={"performance":main,"stress":stress_tests(net,r),"sensitivity":grid,
            "paired_intervals":paired_intervals(pd.DataFrame({s:net[s].ret for s in STRATEGIES}),cash),
            "sensitivity_differences":pd.DataFrame(sensitivities),"quarterly_weights":weights,
            "quarterly_trades":trades,"risk_components":risk,"asset_statistics":asset_stats.rename_axis("asset").reset_index(),
            "correlations":corr.rename_axis("asset").reset_index(),"initial_frontier":fitted}
    return tables, {"growth":growth,"asset_growth":level/level.iloc[0]*100,"rolling":rolling,
                    "drawdown":growth/growth.cummax()-1,"daily_ledger":dailies}

