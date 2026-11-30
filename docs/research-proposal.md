# Research proposal · version 1.0

## Portfolio Optimization and Financial Risk Management
*An Empirical Study of Multi-Asset Portfolios under Different Market Conditions*

An investor can diversify across equities, bonds, gold and listed real estate without estimating expected returns. Estimation introduces a second source of risk. An attractive set of historical weights can be concentrated, costly to maintain, or poorly matched to the next quarter. Our primary outcome is the difference in **realized annualized net Sharpe** for each optimized strategy versus each benchmark. We will report all four differences, including negative ones.

| Question | Evidence |
|---|---|
| How does covariance affect diversification? | Full-period variance decomposition, component risk shares, rolling stock–bond correlations and two fixed stress windows. |
| How does the objective affect allocations? | Initial fitted frontier, portfolio concentration, expected volatility and quarterly weight history. |
| Do optimized allocations improve out-of-sample performance? | Identical execution dates, gross and net NAV, four paired net Sharpe differences and sensitivity to fees and estimation horizon. |
| What drove losses in 2020 Q1 and 2022? | Beginning holdings, linked asset and fee contributions, equity–bond correlations and drawdowns relative to two starting peaks. |

### Investable exposures

The USD study covers the US large-cap equity market ([SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)), a broad investment-grade US bond portfolio ([AGG](https://www.ishares.com/us/products/239458/ishares-core-total-us-bond-market-etf)), US Treasuries with over twenty years to maturity ([TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf)), gold bullion ([GLD](https://www.spdrgoldshares.com/usa/)), and listed real estate equities ([VNQ](https://investor.vanguard.com/investment-products/etfs/profile/vnq)). AGG and TLT can overlap in rate exposure. VNQ holds shares subject to equity-market risk. Five equal capital weights need not contribute equal risk.

### Information, estimates and trades

1. Obtain daily USD distribution- and split-adjusted market closes or their equivalent total-return index for these exact ETFs. Use 31 December 2014 only to anchor the first return. Check every expected exchange session through 31 December 2025 and verify a bond ETF distribution independently. Retain raw files and full precision privately. A changed source must preserve price basis, coverage and cash-distribution treatment.
2. Compute arithmetic close-to-close returns. Use [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) as an opportunity-cost proxy. For an interval from s to t, select the latest observation strictly before the calendar date s, then multiply the annual percentage divided by 100 by calendar days(s,t)/365. This conservative lag allows for releases after market close. A present-day vintage can contain revisions. Model estimation uses the historical mean of these daily cash proxies over the same trading intervals as the asset estimates.
3. Set long-only, fully invested fractional weights each quarter. Fixed rules hold 1/5 in each fund or 60% SPY plus 40% AGG. The minimum-variance rule minimizes w'Σw. The maximum-Sharpe rule maximizes (w'μ − mean daily cash proxy)/sqrt(w'Σw). Estimate μ and Σ from aligned daily simple returns and sample covariance (n−1) over the preceding three calendar years, excluding the execution session. The first window covers the 2015–2017 sample. Set no concentration cap. Plot the initial efficient branch with minimum-variance solves at a grid of target means.
4. Each strategy begins with $100,000 immediately before its first 2018 trade. Credit no interest to this opening cash. At each quarter's first exchange close, let the incoming holdings earn that day's return, then rebalance to targets. New holdings begin earning on the next trading interval. Let holdings drift between trades. Charge 5 basis points on the total dollars bought plus sold. Fund costs from the portfolio itself by solving V_after = V_before − fee × sum(abs(target × V_after − old holdings)). Initial purchases incur fees. Gross NAV uses a parallel zero-cost simulation. Turnover equals half the absolute traded notional divided by pre-trade NAV, including deployment, with initial deployment identified separately. No terminal liquidation is assumed.
5. Use 252 sessions for realized volatility and Sharpe annualization. Compute Sharpe from daily net returns less the contemporaneous lagged cash proxy. CAGR uses exact elapsed calendar days; the opening capital baseline precedes the first evaluation session at the prior close. Maximum drawdown uses the running high including opening capital. Historical one-day 95% VaR uses the linear 95th percentile of losses, ES their mean at or above VaR.
6. Predetermine the first quarter of 2020 and calendar 2022. Use carried positions, previous-close opening NAV and net performance. Report both local drawdown and the worst drawdown from the full-history high within a window. Use start-of-window NAV to scale each asset's cumulative dollar P&L and fees. Contributions add to the period net return. Estimate contemporaneous SPY–AGG and SPY–TLT correlations from the actual sessions within each window.
7. Repeat at 0, 5 and 10 bp and two- and three-year lookbacks on the same evaluation calendar. For the four primary differences, draw 5,000 circular moving-block bootstrap samples with 21-session blocks, using the same dates for every strategy and risk-free series, seed 20261130. Use percentile 95% intervals. These descriptive intervals condition on the realized backtest and omit multiplicity correction. No hyperparameter search or primary benchmark selection follows observation of results.

### Economic interpretation and limits

Cash distributions, drifting weights, costs, estimated mean instability and covariance changes provide observable mechanisms to examine. The five surviving US-listed ETFs form a selected opportunity set; the study cannot generalize to the full investment universe. An adjusted close provides a reinvestment convention. Actual closing executions, bid/ask spreads, taxes and investor-specific market impact can differ. The two historical events have different lengths and do not isolate causal effects.

### Literature and design decisions

- Efficient combinations and covariance as the measure of portfolio risk motivate the minimum-variance rule and frontier. [Markowitz (1952)](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x)
- A common cash comparator and the variability of differential returns motivate the realized performance metric. [Sharpe (1994)](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm)
- The out-of-sample difficulty of beating a simple allocation motivates retaining 1/N and reporting both benchmarks. [DeMiguel, Garlappi and Uppal (2009)](https://doi.org/10.1093/rfs/hhm075)

The machine-readable design is in [study.json](../config/study.json). Freeze this version before backtesting. Record dated changes with rationale and impact.
