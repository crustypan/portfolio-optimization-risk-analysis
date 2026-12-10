# Can Portfolio Optimization Beat a 60/40 Benchmark?

I built a quarterly backtest to test whether portfolios whose weights were estimated from historical returns could beat a traditional 60/40 stock–bond benchmark after trading costs.

## Motivation: Why I started with 60/40

I first came across the 60/40 portfolio in an online video on Bilibili while teaching myself the basics of investing. The idea was easy to follow because the two allocations served different purposes, with 60% in stocks for long-term growth and 40% in bonds for income and a potential cushion when stocks fall. That balance has made 60/40 a longstanding starting point for investors, though its effectiveness depends on how stocks and bonds move together.

After watching the video, I read a CFA Institute report on the historical performance of 60/40 and learned how the relationship between stock and bond returns has changed over time. **I wanted to know what would happen if I let historical data determine the weights each quarter. Would the resulting portfolio hold up over the next quarter, after paying to trade?** [CFA Institute’s historical review of 60/40](https://rpc.cfainstitute.org/research/reports/2025/performance-of-the-60-40-portfolio)

My applied mathematics background gave me the tools to solve for the weights. To interpret those weights, I had to understand what each product would put in the portfolio.

## Asset selection: What I chose to hold

I started by looking for actively traded products that investors could use to get exposure to U.S. stocks, bonds, gold and real estate. I compared what the products held or tracked before deciding what belonged in the model. SPY and AGG gave me the stock and bond holdings for the 60/40 benchmark. I added three products to test what the allocation rules would do with long-term Treasuries, gold and listed real estate.

Once I had selected the five U.S.-listed products, I used a Python script to download each ticker’s daily total-return index from ETFIQ as a JSON file. I checked that all five series covered the same NYSE trading sessions, then calculated daily returns from successive index values, which reflect reinvested distributions. [ETFIQ data for the five tickers](results/input_sources.csv) · [Download script](src/data.py)

| Product | What it holds or tracks | Why I included it |
| --- | --- | --- |
| SPY | S&P 500 large-cap U.S. stocks | The equity side of the 60/40 benchmark |
| AGG | Broad U.S. investment-grade bonds | The bond side of the benchmark, with exposure to government, corporate and mortgage-backed debt |
| TLT | U.S. Treasury bonds with maturities over 20 years | To examine a bond exposure with greater sensitivity to interest rates |
| GLD | Physical gold held in a trust | To include an exposure outside equities and fixed income |
| VNQ | Listed U.S. real estate companies and REITs | To see how much diversification listed real estate added alongside broad equities |

I wanted to see how the five products behaved together. AGG and TLT hold different kinds of bonds, but **both can lose value when interest rates rise**. VNQ invests in real estate through the stock market, so I checked **how closely it moved with SPY**. [Fund sources and research design](docs/research-proposal.md#investable-exposures)

## Methods: How I tested the idea

I used daily returns to measure how closely AGG and TLT moved together, and did the same for VNQ and SPY. I then looked at a portfolio with 20% in each product and calculated **how much each holding contributed to the portfolio’s ups and downs**. That calculation took into account both how much each product moved on its own and how it moved with the others.

Looking at how the five products moved together made me wonder whether I could use those relationships to decide how much to put into each one. I chose **Markowitz’s mean–variance framework** because it gave me a way to turn that question into a set of weights. It accounts for **how much each product moves on its own and how it moves with the others**. [Markowitz (1952)](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x)

$$
\begin{aligned}
\text{Estimated portfolio return} &= w^\top \mu \\
\text{Estimated portfolio volatility} &= \sqrt{w^\top \Sigma w}
\end{aligned}
$$

- $w$ gives the share invested in each product. $w^\top$ writes the same weights as a row.
- $\mu$ gives each product’s estimated annualised average return, based on daily returns.
- $\Sigma$ is the annualised covariance matrix. It captures how much each product varies and how the products move together.

The square root turns portfolio variance, $w^\top \Sigma w$, into volatility.

I tested two ways to set the weights.

1. **Minimum variance.** I used the covariance matrix to find the mix with the **lowest estimated volatility**.
2. **Maximum Sharpe.** I also used historical average returns to find the mix with the **highest estimated return above cash per unit of volatility**. I used the U.S. three-month Treasury yield as a proxy for the cash return. [Sharpe (1994)](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm)

Both rules used the same five products and the same **long-only, fully invested** constraints. The weights were nonnegative and added up to 100%. I estimated the weights using the previous three years, then repeated the test with a two-year window to see how much that choice mattered.

I compared both rules with 60/40 and a five-product equal-weight benchmark across 2,011 trading sessions in 2018–2025. Each portfolio started with $100,000. At the first trading close of each quarter, I rebalanced using estimates that excluded that day’s return. New positions began earning returns on the next trading interval. I let weights drift between trades and deducted 5 basis points per dollar bought or sold from portfolio capital. I used total returns with distributions reinvested and checked an AGG ex-dividend date against the issuer’s published distribution. [Backtest rules](docs/research-proposal.md) · [Data and distribution check](docs/data.md)

## Results: What I found

![Growth of the four portfolios after simulated trading costs](figures/04-net-growth.png)

*Growth of $100,000 across the four portfolios after simulated trading costs. The shaded periods mark the first quarter of 2020 and the 2022 calendar year.*

| Strategy | Compound annual growth | Annualised volatility | Net Sharpe | Maximum drawdown |
| --- | ---: | ---: | ---: | ---: |
| Equal weight | 7.47% | 9.90% | 0.511 | −23.58% |
| 60/40 | 9.46% | 12.02% | 0.593 | −20.94% |
| Minimum variance | 2.59% | 5.77% | 0.012 | −17.77% |
| Maximum Sharpe | 11.93% | 11.44% | 0.814 | −22.72% |

- **The 60/40 benchmark stayed near the top for most of the backtest.** It ranked among the top two by net portfolio value on 1,953 of 2,011 trading days and finished second at $206,173. Its worst drawdown was smaller than maximum Sharpe’s, even though it had the highest annualised volatility of the four. [Performance table](results/performance.csv) · [Reproduce daily portfolio values](#reproduce-the-study)
- **Maximum Sharpe’s lead depended on how much history I used to set the weights.** Using the previous three years of returns, it had a net Sharpe of 0.814 versus 0.593 for 60/40. The paired 95% bootstrap interval for the difference included zero (−0.292 to +0.699). Using two years of history over the same 2018–2025 test period put maximum Sharpe 0.043 Sharpe points behind 60/40. [Sensitivity results](docs/results.md#sensitivity)
- **Lower volatility came with concentrated exposure.** The minimum-variance portfolio put an average of 92.6% of its target allocation in AGG. It had the lowest annualised volatility, yet lost 13.03% in 2022. AGG accounted for about 12.2 percentage points of that loss. [Quarterly target weights](results/quarterly_weights.csv) · [Stress-period attribution](docs/results.md#stress-periods)
- **Long-term Treasuries cushioned losses in 2020 Q1 and deepened them in 2022.** TLT added 4.4 percentage points to the equal-weight portfolio’s return in 2020 Q1 and subtracted 6.6 points in 2022. [Stress-period attribution](docs/results.md#stress-periods)

### [See the full results →](docs/results.md)

## What I learned

Coming from applied mathematics, I taught myself how to look inside an **ETF** and understand what I would actually own. Comparing the five funds taught me about **stocks, investment-grade bonds, long-term Treasuries, gold and listed real estate**. It also helped me see why a **60/40 stock–bond portfolio** can spread risk when stocks and bonds move differently.

I used **mean–variance optimisation** to set the weights and built a **backtest** to see how they performed in the next quarter. I learned how **quarterly rebalancing, weight drift and trading costs** affect the results. Checking an AGG distribution taught me the difference between **price return and total return**, including why a fund’s price can fall on its ex-dividend date. I also learned to read **compound annual growth, annualised volatility, net Sharpe and maximum drawdown** together. Each answers a different question about how the portfolio performed. [Distribution audit](results/distribution_check.csv)

I expected the optimised portfolios to beat 60/40 easily. Instead, **60/40 stayed near the top for most of the backtest and finished second**. The **stress-period attribution** showed me that long-term Treasuries cushioned losses in one period and added to them in another. That gave me a reason to learn more about **interest rates, the broader economy and investor behaviour**.

The study uses a fixed, U.S.-centred set of five products selected in hindsight and examines two stress episodes. The bootstrap intervals describe the realised backtest, and the cost scenarios approximate trading frictions.

### [Finance learning notes (学习资料) →](学习资料.md)

## Reproduce the study

<details>
<summary>Environment setup and commands</summary>

Use Python 3.10 with the system command `pdftotext` (Poppler). From the repository root, run these commands in a shell. Choose a private working directory outside the public repository. Commands below use a sibling directory. Set up a fresh virtual environment for an independent run. The fetch command verifies an existing snapshot. Pass a new empty directory to refresh from source.

```sh
export STUDY_PRIVATE="$(pwd -P)/../private"
mkdir -p "$STUDY_PRIVATE"/cache "$STUDY_PRIVATE"/tmp "$STUDY_PRIVATE"/audit
export TMPDIR="$STUDY_PRIVATE/tmp" XDG_CACHE_HOME="$STUDY_PRIVATE/cache" MPLCONFIGDIR="$STUDY_PRIVATE/cache/mpl"
export PIP_CACHE_DIR="$STUDY_PRIVATE/cache/pip" JUPYTER_RUNTIME_DIR="$STUDY_PRIVATE/jupyter/runtime"
export JUPYTER_DATA_DIR="$STUDY_PRIVATE/jupyter/data" JUPYTER_CONFIG_DIR="$STUDY_PRIVATE/jupyter/config"
export IPYTHONDIR="$STUDY_PRIVATE/jupyter/ipython" XDG_CONFIG_HOME="$STUDY_PRIVATE/cache/config"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1 MPLBACKEND=Agg
python3.10 -m venv "$STUDY_PRIVATE/.venv"
. "$STUDY_PRIVATE/.venv/bin/activate"
python -m pip install -r requirements.txt
export PORTFOLIO_RAW="$STUDY_PRIVATE/raw" PORTFOLIO_AUDIT="$STUDY_PRIVATE/audit"
python -m src.data "$PORTFOLIO_RAW"
python -m unittest discover -v -s tests
python run.py study --raw "$PORTFOLIO_RAW" --audit "$PORTFOLIO_AUDIT"
python run.py notebooks --raw "$PORTFOLIO_RAW" --audit "$PORTFOLIO_AUDIT"
```

The study command regenerates the [study report](docs/study-report.md), [detailed results](docs/results.md), figures and summary tables. The root README is maintained separately. The audit directory receives full-precision working series and a daily holdings/P&L ledger. See the [five executed notebooks](notebooks/) or follow the [financial learning roadmap](docs/learning-roadmap.md).

</details>
