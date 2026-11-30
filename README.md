# Portfolio Optimization and Financial Risk Management
*An Empirical Study of Multi-Asset Portfolios under Different Market Conditions*

Can historical optimization improve risk-adjusted returns after trading costs? Four long-only portfolios invest in five US-listed ETFs. They start with $100,000, rebalance quarterly using the preceding three years, and pay 5 basis points per dollar bought or sold. The evaluation covers 2,011 trading sessions in 2018–2025.

| strategy         | CAGR   | Annual vol.   | Net Sharpe   | Max DD   | 1d VaR   | 1d ES   | Turnover/yr   | Fees (USD)   |
|:-----------------|:-------|:--------------|:-------------|:---------|:---------|:--------|:--------------|:-------------|
| Equal weight     | 7.47%  | 9.90%         | 0.511        | -23.58%  | 0.95%    | 1.45%   | 15.34%        | $143         |
| 60/40            | 9.46%  | 12.02%        | 0.593        | -20.94%  | 1.12%    | 1.82%   | 13.31%        | $126         |
| Minimum variance | 2.59%  | 5.77%         | 0.012        | -17.77%  | 0.53%    | 0.84%   | 10.64%        | $89          |
| Maximum Sharpe   | 11.93% | 11.44%        | 0.814        | -22.72%  | 1.16%    | 1.67%   | 77.39%        | $724         |

![Net portfolio wealth](figures/04-net-growth.png)

*From $100,000, maximum Sharpe ended at $246,469 and 60/40 at $206,173 after costs. Shading marks 2020 Q1 and 2022.*

- Maximum Sharpe exceeded 60/40 by +0.220 in the primary specification. Its paired 95% interval [-0.292, +0.699] crosses zero. A two-year estimation window changed the difference to -0.043.
- Minimum variance reduced annual volatility to 5.77%, against 9.90% for equal weight. Its net Sharpe was 0.012.
- Minimum variance returned +1.17% in 2020 Q1 and -13.03% in 2022. AGG drove most of the latter loss.

## Data

SPY represents large US stocks, AGG broad investment-grade bonds, TLT long Treasuries, GLD gold and VNQ listed real estate. Daily total returns use ETFIQ's distribution-reinvested index, as of 2026-11-27. The five series share 2,766 return intervals in 2015–2025. Cash accrues at the latest eligible H.15 three-month constant-maturity yield, the series published by FRED as DGS3MO. [Sources and rights](docs/data.md) · [ETFIQ](https://etfiq.com/data/) · [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)

## Methods

Equal weight holds 20% per ETF; 60/40 holds SPY and AGG. The optimized portfolios use the sample covariance matrix; maximum Sharpe also uses sample mean returns and the historical cash proxy. Target weights take effect after the first trading close of each quarter, using information through the prior close. Positions drift between trades. A self-financing rebalance pays costs out of capital. The initial purchase is charged and no final liquidation is assumed. The complete estimation rules, tax treatment assumptions and bootstrap design are in the [pre-analysis protocol](docs/research-proposal.md).

## Results

**Diversification.** At equal capital weights, VNQ accounted for 35.6% of variance. Cross-asset covariance terms contributed 43.7% of total variance. AGG and TLT share interest-rate exposure; VNQ's listed equities moved closely with SPY. [Asset results and figures](docs/results.md#asset-risk)

**Optimized weights.** The initial minimum-variance allocation put 89.3% in AGG. Maximum Sharpe chose 27.8% SPY and 3.3% GLD. Across the evaluation, maximum Sharpe incurred $724 in nominal fees, compared with $126 for 60/40. [Quarterly weights](results/quarterly_weights.csv) · [Trades and fees](results/quarterly_trades.csv)

**Estimation sensitivity.** With the primary window, maximum Sharpe exceeded equal weight by +0.303, with a 95% interval of [-0.122, +0.711]. Shortening the lookback reversed its ranking against 60/40. The four paired intervals are descriptive, condition on the realized strategies and are unadjusted for multiple comparisons. [All cost scenarios, lookbacks and intervals](docs/results.md#sensitivity)

## Stress Periods

SPY–TLT correlation was -0.51 in 2020 Q1 and 0.08 in 2022. Under equal weighting, TLT contributed +4.4 and -6.6 percentage points, respectively. Actual carried positions determine the contributions. The quarter and the calendar year have different lengths. [Event returns, both drawdown definitions and attribution](docs/results.md#stress-periods)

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
