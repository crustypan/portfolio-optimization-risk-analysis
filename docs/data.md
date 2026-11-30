# Data dictionary and audit

| Input or derived field | Units and use |
|---|---|
| ETFIQ `dates`, `tri` | Exchange date and total-return index rebased to 100 at the fund's inception. Cash distributions are reinvested on the ex-date. Ratios of successive index observations give simple USD total returns. |
| ETFIQ `close` | Vendor market close per share on the split-adjusted share basis. Used privately to reconcile the AGG distribution. |
| H.15 `RIFLGFCM03_N.B` | Daily US Treasury constant maturity, 3 months, annual percentage, investment basis. This is the Board release underlying FRED DGS3MO. Use valid published observations (status A). |
| `quote_age_days`, `interval_days` | Calendar days from the quote to the starting close, and between the two closes. Multiply annual percentage by interval days / 36,500. |
| `target`, `before_*`, `turnover` | Target allocation, allocation just before execution, and half the absolute traded notional divided by pre-trade wealth. Fees apply to the full traded notional. |
| `VaR_95`, `ES_95` | Positive daily loss units, expressed as decimals in CSVs. Quantile and tail mean use the same daily net series. |
| `SPY` through `VNQ` in the stress table | Contributions as fractions of opening window wealth. Adding the negative fee contribution gives the window's net return. |

**Sources and rights.** ETFIQ computes the total-return index. It permits reuse with attribution. The underlying vendor closing prices, issuer distribution report, and all raw files are excluded from the public release. The input-source table identifies each fund, date and link. Images show independently computed research summaries and rebased values derived from the attributed index. [ETFIQ data licence](https://etfiq.com/license/) · [Fund-specific source links](../results/input_sources.csv)

**Rate provenance.** The download uses the Federal Reserve Board's H.15 archive. Its investment-basis three-month series is cross-checked against the FRED observations on 2 January 2015, 23 March 2020 and 31 December 2025. The three checks cover the beginning, a stress episode and the study endpoint. The latest available release has retrospective-vintage risk. [H.15 download](https://www.federalreserve.gov/datadownload/Choose.aspx?rel=H15) · [FRED table](https://fred.stlouisfed.org/data/DGS3MO)

**Distribution audit.** The download reads BlackRock's 2025 tax supplement, locates AGG's 1 December distribution row and matches its USD amount to the split-adjusted close calculation. The validation threshold is 0.1 bp. Rounding in the provider index can cause a small residual. [Issuer report](https://www.blackrock.com/us/financial-professionals/literature/tax-information/2025-ishares-distribution-summary-stamped.pdf) · [Measured discrepancy](../results/distribution_check.csv)

**Session checks.** The pipeline requires each asset to match all expected XNYS sessions, starting with the 2014-12-31 anchor. Scheduled market closures have no daily return. No asset-specific exclusions or price imputation were needed. Maximum observed absolute moves and their dates are recorded per asset. Large genuine moves remain in the risk measures. [Coverage](../results/coverage.csv) · [Largest moves](../results/asset_statistics.csv)

**Input preservation.** The downloader builds a timestamped SHA-256 manifest in the chosen private snapshot directory. A completed snapshot is rechecked instead of overwritten. A later download may represent revised values and have a different hash. For a vintage comparison, fetch into a new directory and retain both.

