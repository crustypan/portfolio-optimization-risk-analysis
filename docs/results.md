# Results in detail

## Asset risk

![Growth of $100](../figures/01-asset-growth.png)

*SPY finished at $400 per $100, while TLT finished at $93.*

![Correlations](../figures/02-correlations.png)

*The full-period SPY–VNQ correlation was 0.72; SPY–TLT reached -0.51 in 2020 Q1.*

![Initial efficient frontier](../figures/03-efficient-frontier.png)

*Before the first trade, fitted annual volatility was 2.9% at minimum variance and 3.7% at maximum Sharpe.*

![Allocations and turnover](../figures/06-weights-turnover.png)

*Across 32 trades, minimum variance allocated an average 92.6% to AGG. Maximum Sharpe traded 77.4% of NAV annually on a one-way basis.*

![Net wealth](../figures/04-net-growth.png)

*From $100,000, maximum Sharpe ended at $246,469 and 60/40 at $206,173 after costs. Shading marks 2020 Q1 and 2022.*

![Drawdowns](../figures/05-drawdowns.png)

*The deepest decline was -23.6% for equal weight and -17.8% for minimum variance.*

## Stress periods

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

![Realized stress attribution](../figures/07-stress-attribution.png)

*In 2022 AGG contributed -12.2 percentage points to minimum variance’s -13.0% result.*

[All five asset contributions and fee residual](../results/stress.csv)

## Sensitivity

Net annualized Sharpe by estimation window (years) and cost per traded dollar (bp).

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
