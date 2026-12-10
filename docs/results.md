# Results in detail

## Asset risk

![Growth of $100 in each fund](../figures/01-asset-growth.png)

*Each line tracks a hypothetical $100 investment in one fund, with distributions reinvested. SPY finished at $400 per $100, while TLT finished at $93.*

![Full-period and rolling correlations](../figures/02-correlations.png)

*The heatmap uses all daily returns. At right, each point uses only the latest 63 trading sessions to show how the stock–bond relationships changed over time. The full-period SPY–VNQ correlation was 0.72. For 2020 Q1 as a whole, the SPY–TLT correlation was -0.51.*

![Initial efficient frontier](../figures/03-efficient-frontier.png)

*The curve shows the lowest estimated volatility for each target return. The four dots show where the strategies sat using only the 2015–2017 data. Before the first trade, fitted annual volatility was 2.9% at minimum variance and 3.7% at maximum Sharpe.*

![Quarterly weights and turnover](../figures/06-weights-turnover.png)

*The stacked bars show the target weights at each rebalance. The bottom panel shows one-way turnover, calculated as half the total dollars bought and sold divided by portfolio value before the trade. Across 32 allocation dates, minimum variance allocated an average 92.6% to AGG. Maximum Sharpe traded 77.4% of NAV annually on a one-way basis.*

![Portfolio value after trading costs](../figures/04-net-growth.png)

*The inset zooms in on the same four net portfolio values during 2020 Q1. From $100,000, maximum Sharpe ended at $246,469 and 60/40 at $206,173 after costs. Shading marks 2020 Q1 and 2022.*

![Portfolio drawdowns](../figures/05-drawdowns.png)

*Each line measures how far a portfolio fell below its own previous high. Zero means it was at a high, and a lower line means a deeper loss. The deepest decline was -23.6% for equal weight and -17.8% for minimum variance.*

## Stress periods

**Window DD** measures the deepest drawdown using only the opening value and peaks within that window. **Full-peak DD** also allows the reference peak to come from before the window.

| Window   | Strategy         |   Days | Net return   | Window DD   | Full-peak DD   |   SPY/AGG |   SPY/TLT |
|:---------|:-----------------|-------:|:-------------|:------------|:---------------|----------:|----------:|
| 2022     | Equal weight     |    251 | -18.23%      | -23.58%     | -23.58%        |     0.322 |     0.085 |
| 2022     | 60/40            |    251 | -15.94%      | -20.57%     | -20.77%        |     0.322 |     0.085 |
| 2022     | Minimum variance |    251 | -13.03%      | -16.90%     | -17.77%        |     0.322 |     0.085 |
| 2022     | Maximum Sharpe   |    251 | -15.76%      | -22.63%     | -22.72%        |     0.322 |     0.085 |
| 2020 Q1  | Equal weight     |     62 | -3.03%       | -16.64%     | -16.64%        |     0.155 |    -0.507 |
| 2020 Q1  | 60/40            |     62 | -10.37%      | -20.94%     | -20.94%        |     0.155 |    -0.507 |
| 2020 Q1  | Minimum variance |     62 | 1.17%        | -10.32%     | -10.32%        |     0.155 |    -0.507 |
| 2020 Q1  | Maximum Sharpe   |     62 | -2.00%       | -12.14%     | -12.14%        |     0.155 |    -0.507 |

![Stress-period attribution](../figures/07-stress-attribution.png)

*Each asset’s gain or loss is divided by the portfolio’s opening value to get its contribution in percentage points. These contributions and trading costs add up to the net return, marked by the diamond. In 2022 AGG contributed -12.2 percentage points to minimum variance’s -13.0% result.*

[All five asset contributions and fee residual](../results/stress.csv)

## Sensitivity

The table holds the 2018–2025 evaluation period fixed and varies how many years of history go into each rebalance and the fee per dollar traded. The entries are annualized net Sharpe ratios.

|   years |   fee_bp |   60/40 |   Equal weight |   Maximum Sharpe |   Minimum variance |
|--------:|---------:|--------:|---------------:|-----------------:|-------------------:|
|   2.000 |    0.000 |   0.594 |          0.512 |            0.559 |              0.040 |
|   2.000 |    5.000 |   0.593 |          0.511 |            0.550 |              0.037 |
|   2.000 |   10.000 |   0.592 |          0.509 |            0.542 |              0.035 |
|   3.000 |    0.000 |   0.594 |          0.512 |            0.820 |              0.014 |
|   3.000 |    5.000 |   0.593 |          0.511 |            0.814 |              0.012 |
|   3.000 |   10.000 |   0.592 |          0.509 |            0.807 |              0.010 |

### Paired differences

| optimized        | benchmark    |   difference |   lower95 |   upper95 |
|:-----------------|:-------------|-------------:|----------:|----------:|
| Minimum variance | Equal weight |       -0.499 |    -0.881 |    -0.142 |
| Minimum variance | 60/40        |       -0.581 |    -1.201 |    -0.038 |
| Maximum Sharpe   | Equal weight |        0.303 |    -0.122 |     0.711 |
| Maximum Sharpe   | 60/40        |        0.220 |    -0.292 |     0.699 |

Circular blocks of 21 sessions, 5,000 paired replications. The primary lookback is three years at 5 bp. [All sensitivity differences](../results/sensitivity_differences.csv) · [Full metrics](../results/sensitivity.csv)

Total-return inputs are computed by ETFIQ, as of 2026-11-27. [Source links and rights](data.md).
