"""Write paper-style Markdown using the same numeric objects as the figures."""
from .data import BASE, ASSETS
from .figures import FILES


def write_report(t,p,rf,raw):
    s=t["performance"].set_index("strategy")
    event=t["stress"].set_index(["period","strategy"])
    delta=t["paired_intervals"].set_index(["optimized","benchmark"])
    risk=t["risk_components"].set_index("asset")
    orders=t["quarterly_weights"]
    date=orders.date.min()
    first=orders.query("date==@date").set_index("strategy")
    mv,mx="Minimum variance","Maximum Sharpe"
    a,b=delta.loc[mx,"60/40"],delta.loc[mx,"Equal weight"]
    short=t["sensitivity_differences"].query("years==2 and fee_bp==5 and optimized==@mx and benchmark=='60/40'").iloc[0]
    top=s.copy()
    for key in ["CAGR","volatility","max_drawdown","VaR_95","ES_95","turnover_pa"]:
        top[key]=top[key].map("{:.2%}".format)
    top.sharpe=top.sharpe.map("{:.3f}".format)
    top.total_fees_usd=top.total_fees_usd.map("\u0024{:,.0f}".format)
    top=top.drop(columns="ending_nav")
    top.columns=["CAGR","Annual vol.","Net Sharpe","Max DD","1d VaR","1d ES","Turnover/yr","Fees (USD)"]
    units=rf.loc[p["growth"].index[1:]]
    asof=", ".join(sorted(t["input_sources"].as_of.unique()))
    biggest=risk.share_of_total.idxmax()
    cross=risk.covariance_with_others.sum()/(risk.covariance_with_others.sum()+risk.variance_diagonal.sum())
    table=top.to_markdown(disable_numparse=True)
    captions=[
      f"SPY finished at \u0024{p['asset_growth'].SPY.iloc[-1]:.0f} per \u0024100, while TLT finished at \u0024{p['asset_growth'].TLT.iloc[-1]:.0f}.",
      f"The full-period SPY–VNQ correlation was {t['correlations'].set_index('asset').at['SPY','VNQ']:.2f}; SPY–TLT reached {event.loc[('2020 Q1','60/40'),'SPY_TLT']:.2f} in 2020 Q1.",
      f"Before the first trade, fitted annual volatility was {first.loc[mv,'fitted_vol']:.1%} at minimum variance and {first.loc[mx,'fitted_vol']:.1%} at maximum Sharpe.",
      f"From \u0024100,000, maximum Sharpe ended at \u0024{s.loc[mx,'ending_nav']:,.0f} and 60/40 at \u0024{s.loc['60/40','ending_nav']:,.0f} after costs. Shading marks 2020 Q1 and 2022.",
      f"The deepest decline was {s.loc['Equal weight','max_drawdown']:.1%} for equal weight and {s.loc[mv,'max_drawdown']:.1%} for minimum variance.",
      f"Across {orders.date.nunique()} trades, minimum variance allocated an average {orders.loc[orders.strategy.eq(mv),'AGG'].mean():.1%} to AGG. Maximum Sharpe traded {s.loc[mx,'turnover_pa']:.1%} of NAV annually on a one-way basis.",
      f"In 2022 AGG contributed {event.loc[('2022',mv),'AGG']*100:.1f} percentage points to minimum variance’s {event.loc[('2022',mv),'net_return']:.1%} result."
    ]
    findings=[
      f"Maximum Sharpe exceeded 60/40 by {a.difference:+.3f} in the primary specification. Its paired 95% interval [{a.lower95:+.3f}, {a.upper95:+.3f}] crosses zero. A two-year estimation window changed the difference to {short.difference:+.3f}.",
      f"Minimum variance reduced annual volatility to {s.loc[mv,'volatility']:.2%}, against {s.loc['Equal weight','volatility']:.2%} for equal weight. Its net Sharpe was {s.loc[mv,'sharpe']:.3f}.",
      f"Minimum variance returned {event.loc[('2020 Q1',mv),'net_return']:+.2%} in 2020 Q1 and {event.loc[('2022',mv),'net_return']:+.2%} in 2022. AGG drove most of the latter loss."
    ]
    content=f"""# Portfolio Optimization and Financial Risk Management
*An Empirical Study of Multi-Asset Portfolios under Different Market Conditions*

Can historical optimization improve risk-adjusted returns after trading costs? Four long-only portfolios invest in five US-listed ETFs. They start with $100,000, rebalance quarterly using the preceding three years, and pay 5 basis points per dollar bought or sold. The evaluation covers {len(units):,} trading sessions in 2018–2025.

{table}

![Net portfolio wealth](figures/04-net-growth.png)

*{captions[3]}*

- {findings[0]}
- {findings[1]}
- {findings[2]}

## Data

SPY represents large US stocks, AGG broad investment-grade bonds, TLT long Treasuries, GLD gold and VNQ listed real estate. Daily total returns use ETFIQ's distribution-reinvested index, as of {asof}. The five series share {len(p['asset_growth'])-1:,} return intervals in 2015–2025. Cash accrues at the latest eligible H.15 three-month constant-maturity yield, the series published by FRED as DGS3MO. [Sources and rights](docs/data.md) · [ETFIQ](https://etfiq.com/data/) · [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)

## Methods

Equal weight holds 20% per ETF; 60/40 holds SPY and AGG. The optimized portfolios use the sample covariance matrix; maximum Sharpe also uses sample mean returns and the historical cash proxy. Target weights take effect after the first trading close of each quarter, using information through the prior close. Positions drift between trades. A self-financing rebalance pays costs out of capital. The initial purchase is charged and no final liquidation is assumed. The complete estimation rules, tax treatment assumptions and bootstrap design are in the [pre-analysis protocol](docs/research-proposal.md).

## Results

**Diversification.** At equal capital weights, {biggest} accounted for {risk.loc[biggest,'share_of_total']:.1%} of variance. Cross-asset covariance terms contributed {cross:.1%} of total variance. AGG and TLT share interest-rate exposure; VNQ's listed equities moved closely with SPY. [Asset results and figures](docs/results.md#asset-risk)

**Optimized weights.** The initial minimum-variance allocation put {first.loc[mv,'AGG']:.1%} in AGG. Maximum Sharpe chose {first.loc[mx,'SPY']:.1%} SPY and {first.loc[mx,'GLD']:.1%} GLD. Across the evaluation, maximum Sharpe incurred \u0024{s.loc[mx,'total_fees_usd']:,.0f} in nominal fees, compared with \u0024{s.loc['60/40','total_fees_usd']:,.0f} for 60/40. [Quarterly weights](results/quarterly_weights.csv) · [Trades and fees](results/quarterly_trades.csv)

**Estimation sensitivity.** With the primary window, maximum Sharpe exceeded equal weight by {b.difference:+.3f}, with a 95% interval of [{b.lower95:+.3f}, {b.upper95:+.3f}]. Shortening the lookback reversed its ranking against 60/40. The four paired intervals are descriptive, condition on the realized strategies and are unadjusted for multiple comparisons. [All cost scenarios, lookbacks and intervals](docs/results.md#sensitivity)

## Stress Periods

SPY–TLT correlation was {event.loc[('2020 Q1','60/40'),'SPY_TLT']:.2f} in 2020 Q1 and {event.loc[('2022','60/40'),'SPY_TLT']:.2f} in 2022. Under equal weighting, TLT contributed {100*event.loc[('2020 Q1','Equal weight'),'TLT']:+.1f} and {100*event.loc[('2022','Equal weight'),'TLT']:+.1f} percentage points, respectively. Actual carried positions determine the contributions. The quarter and the calendar year have different lengths. [Event returns, both drawdown definitions and attribution](docs/results.md#stress-periods)

## Limitations

The equity and bond opportunity set is US-centric and fixed in hindsight. Only two stress episodes occur in the comparison. Expected returns are noisy, and optimized weights can concentrate. Historical adjusted series and the cash-rate vintage may be revised. Index returns approximate reinvestment; actual close executions, spreads, taxes and market impact vary. The positive primary Sharpe estimate for maximum Sharpe does not establish a durable advantage across investment horizons.

## Reproduction

Use Python 3.10 with the system command `pdftotext` (Poppler). From the repository root, run these commands in a shell. Choose a private working directory outside the public repository. Commands below use a sibling directory. Set up a fresh virtual environment for an independent run. The fetch command verifies an existing snapshot. Pass a new empty directory to refresh from source.

```sh
export STUDY_PRIVATE="$(pwd -P)/../private"
mkdir -p "$STUDY_PRIVATE"/cache "$STUDY_PRIVATE"/tmp "$STUDY_PRIVATE"/audit
export TMPDIR="$STUDY_PRIVATE/tmp" XDG_CACHE_HOME="$STUDY_PRIVATE/cache" MPLCONFIGDIR="$STUDY_PRIVATE/cache/mpl"
export PIP_CACHE_DIR="$STUDY_PRIVATE/cache/pip" JUPYTER_RUNTIME_DIR="$STUDY_PRIVATE/jupyter/runtime"
export JUPYTER_DATA_DIR="$STUDY_PRIVATE/jupyter/data" JUPYTER_CONFIG_DIR="$STUDY_PRIVATE/jupyter/config"
export IPYTHONDIR="$STUDY_PRIVATE/jupyter/ipython" XDG_CONFIG_HOME="$STUDY_PRIVATE/cache/config"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1 MPLBACKEND=Agg
python3 -m venv "$STUDY_PRIVATE/.venv"
. "$STUDY_PRIVATE/.venv/bin/activate"
python -m pip install -r requirements.txt
export PORTFOLIO_RAW="$STUDY_PRIVATE/raw" PORTFOLIO_AUDIT="$STUDY_PRIVATE/audit"
python -m src.data "$PORTFOLIO_RAW"
python -m unittest discover -v -s tests
python run.py study --raw "$PORTFOLIO_RAW" --audit "$PORTFOLIO_AUDIT"
python run.py notebooks --raw "$PORTFOLIO_RAW" --audit "$PORTFOLIO_AUDIT"
```

The study command regenerates both reports, the figures and the summary tables. The audit directory receives full-precision working series and a daily holdings/P&L ledger. See the [five executed notebooks](notebooks/) or follow the [financial learning roadmap](docs/learning-roadmap.md).

## References

- Harry Markowitz (1952). Portfolio Selection. [Journal of Finance](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x)
- William F. Sharpe (1994). The Sharpe Ratio. [Author's text](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm)
- Victor DeMiguel, Lorenzo Garlappi and Raman Uppal (2009). Optimal Versus Naive Diversification. [Review of Financial Studies](https://doi.org/10.1093/rfs/hhm075)
"""
    (BASE/"README.md").write_text(content)
    sections=["# Results in detail","## Asset risk"]
    titles=["Growth of $100","Correlations","Initial efficient frontier","Net wealth","Drawdowns","Allocations and turnover","Realized stress attribution"]
    def figure(i):
        return f"![{titles[i]}](../figures/{FILES[i]}.png)\n\n*{captions[i]}*"
    sections.extend(figure(i) for i in [0,1,2,5,3,4])
    ev=t["stress"][["period","strategy","sessions","net_return","window_drawdown","full_peak_drawdown","SPY_AGG","SPY_TLT"]].copy()
    for col in ["net_return","window_drawdown","full_peak_drawdown"]:
        ev[col]=ev[col].map("{:.2%}".format)
    ev.columns=["Window","Strategy","Days","Net return","Window DD","Full-peak DD","SPY/AGG","SPY/TLT"]
    grid=t["sensitivity"].pivot(index=["years","fee_bp"],columns="strategy",values="sharpe").reset_index()
    sections.extend(["## Stress periods",ev.to_markdown(index=False,floatfmt=".3f"),figure(6),
                     "[All five asset contributions and fee residual](../results/stress.csv)",
                     "## Sensitivity","Net annualized Sharpe by estimation window (years) and cost per traded dollar (bp).",
                     grid.to_markdown(index=False,floatfmt=".3f"),"### Paired differences",
                     t["paired_intervals"].to_markdown(index=False,floatfmt=".3f"),
                     "Circular blocks of 21 sessions, 5,000 paired replications. The primary lookback is three years at 5 bp. [All sensitivity differences](../results/sensitivity_differences.csv) · [Full metrics](../results/sensitivity.csv)",
                     f"Total-return inputs are computed by ETFIQ, as of {asof}. [Source links and rights](data.md)."])
    (BASE/"docs/results.md").write_text("\n\n".join(sections)+"\n")

