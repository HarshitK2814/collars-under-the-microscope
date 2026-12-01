# Collars Under the Microscope

### A $20bn fund hedges the S&P 500 with a put-spread collar that resets on fixed calendar quarters. How much of its result is luck in the reset day, and is the hedge worth it?

![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Data](https://img.shields.io/badge/data-100%25%20free%20(no%20OptionMetrics)-2ea44f)
![Pre-registered](https://img.shields.io/badge/hypotheses-pre--registered-8250df)
![Test](https://img.shields.io/badge/historical%20test-now%20seen-cf222e)
![Pricer](https://img.shields.io/badge/strike%20error-0.34%20pp%20over%2028%20quarters-0969da)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **Research status:** All historical periods have now been inspected. Results below are model-based simulations, not realized fund P&L or a currently untouched test. Same-close fills are not demonstrated executable. Costs and capacity are uncertain; see [rigor evidence](research/rigor_evidence.md) and [settlement stress](research/industry_rigor_2026-12-01.md).

> **TL;DR.** We rebuilt a large hedged-equity fund's SEC-disclosed collar (buy a 95% put, sell an 80% put, sell a
> call that pays for both, reset each quarter) with a free-data volatility surface. The surface reproduces the
> fund's actual N-PORT call strikes to **0.34 cap points over 28 quarters**, its NAV at **0.989 monthly
> correlation**. An earlier single-chain comparison is invalidated as validation because timestamp alignment cannot be established. In the 2020–23 historical test, now seen, the *same modeled rule*
> returned **3.4% to 10.7% a year depending only on the reset day**. A three-tranche ladder cut that dispersion
> 1.73× at no significant cost, and against a beta-matched stock/T-bill mix the collar added no Sharpe.

![Same rule, different reset day](results/figures/fan_test.png)

---

## 1. The research: what the filings say

* **Form 497K (summary prospectus):** the fund holds S&P 500 stocks and an index collar: a long put about 5% below
  the market, a short put about 20% below, and a short call struck so the package costs roughly nothing, with hedge
  periods fixed to **calendar quarters**.
* **Form N-PORT (28 quarterly holdings filings):** quarter-end expiries at 0.95 / 0.80 × the index, exactly as
  described; total assets $20.27bn.

Verbatim quotes, accession numbers and the strike table: [`research/institutional_methodology.md`](research/institutional_methodology.md).

## 2. The gap

| What is missing | Why it matters |
|---|---|
| **Reset-timing risk matters for collars.** Braun et al. (2023) already study quarterly put-spread collar timing luck; this project is a free-data reconstruction, not the first study. | Investors judge the fund on one draw from 63 possible reset days. |
| **Option data costs money.** Academic collar studies use OptionMetrics. | A free-data pricer must prove itself against real strikes before its backtest means anything. |
| **The right benchmark is rarely used.** A collar with delta ≈ 0.45 should be compared with ~45% equity + T-bills, not the S&P 500. | Against the wrong benchmark any hedge looks either brilliant or useless. |
| **Extensions require careful validation.** Tranching is studied in prior literature; historical experiments here have since been examined. | |

## 3. Our solution

```mermaid
flowchart LR
    A["497K + 28 N-PORTs<br/>95/80 put spread, short call, quarterly"] --> B["Free data<br/>Cboe VIX family + strategy indices, FRED, Yahoo"]
    B --> C["4-parameter vol surface<br/>fitted on 2011-16, then frozen"]
    C --> D["Compare<br/>fund strikes and NAV"]
    D --> E["Event-driven collar backtester<br/>Black-76, daily Greeks, bid/ask in vol pts"]
    E --> F["63 reset phases, 21 ladders,<br/>vol-unit strikes, Greek attribution"]
    F --> G["Pre-register + freeze<br/>hash 02978b50f111"]
    G --> H["Historical test 2020-23; now examined"]
```

| Validation of the free-data pricer | Result |
|---|---|
| Model call strike vs the fund's actual strike, 28 quarters | mean absolute error **0.34 pp**, correlation 0.92 |
| Reconstructed collar vs the fund's NAV, 2020-23 | monthly correlation **0.989** |
| Prior single-chain comparison | **Invalidated as validation**: timestamp alignment and acquisition authorization unverified; preserved as historical record |
| Manager's two sister funds (similar disclosed overlays, calendars offset 1 and 2 months) | tracked at 0.985-0.987 |

![Model vs actual caps](results/figures/nport_caps.png)

## 4. Historical results (2020-23; now examined)

| | Hypothesis | Result | Verdict |
|---|---|---|---|
| **Timing luck** | - | same rule, 63 reset days: **3.4% to 10.7%/yr**; max drawdown -12.5% to -19.8% | Large |
| **H1** | A 3-tranche ladder cuts dispersion ≥ 2× at no cost | ratio **1.73** [1.39, 3.05]; cost -1.45%/yr (p 0.285) | Partially supported |
| **H2** | Volatility-scaled strikes give more stable hedging | more stable in 16% of phases (76% in-sample) | Not supported; reversed in the historical test period |
| **H3** | The collar beats a beta-matched stock/T-bill mix | Sharpe 0.56 vs 0.51, diff +0.05 [-0.37, 0.40]; CVaR 5.6% vs 4.3% | Expensive low-beta |

| ![Sister funds](results/figures/sister_funds.png) | ![Greek attribution](results/figures/attribution_test.png) |
|---|---|

## 5. What we learned

1. **The reset day is a 7-point-a-year lottery** for an identical rule, and the fund's calendar ranked 21st of 63.
2. **The sister funds use staggered calendars.** Their reported NAV differences cannot be attributed solely to reset timing: holdings, costs and other implementation details may differ.
3. **Laddering helps, but not 2×.** The observed 1.73× ratio is sample-dependent; tranche correlations determine the benefit and there is no universal √3 bound.
4. **Who earns the variance premium:** the long 95% put costs 2.3%/yr; the short 80% put (+1.2%) and short call
   (+1.6%) earn it. The hedged fund is partly a crash-skew seller.

The historical chain figure is retained in the repository, but is not valid evidence of pricing accuracy until its timing and data authorization are established.

## 6. How we kept it honest

* Pre-registration frozen (hash `02978b50f111`) before 2020-23 could load; code and config hashes in
  `research/sources/prereg_freeze_sha256.txt`.
* `tests/test_engine.py::test_no_lookahead` shocks all data after a date and checks every earlier NAV is unchanged.
* **Caveat we pre-committed to:** test-period tracking error to the Cboe collar index was 3.7%/yr, above the 2%
  threshold, so test results are labelled *indicative* (0.6-1.5%/yr outside 2020-23).
* Every run, including failures: [`research/experiment_log.md`](research/experiment_log.md).

## 7. Reproduce

```bash
pip install -e ./qcore -e .
echo "SEC_USER_AGENT=Your Name your@email" > .env
python scripts/run.py download
python scripts/extract_sec_quotes.py
python -c "from collars.data import nport; nport.build()"
python scripts/calibrate.py
python scripts/run.py fit-strikes
python scripts/run.py track   --period development,validation
python scripts/run.py analyse --period development,validation
PREREG_HASH=02978b50f111 python scripts/run.py analyse --period test,recent
PREREG_HASH=02978b50f111 python scripts/run.py robust  --period test
PREREG_HASH=02978b50f111 python scripts/nport_strikes.py --period test
python scripts/sister_funds.py
# Optional: validate only a locally supplied authorized, timestamped snapshot
python scripts/validate_real_chain.py
python scripts/figures.py
pytest
```

## 8. Repository map

```
src/collars/data/       Cboe, FRED, Yahoo, SEC N-PORT downloads and parsers
src/collars/pricing.py  Black-76, Greeks, zero-cost strike solver
src/collars/surface.py  sigma(K, tau) = c * sigma_VS(tau) + a x + b x^2 on the VIX term structure
src/collars/indices.py  Cboe strategy-index replication for calibration
src/collars/engine.py   event-driven backtester (close-bar convention, bid/ask fills, dividends)
src/collars/strategy.py collar, phases, ladders, vol-unit strikes, beta-matched benchmark
src/collars/analysis.py stationary block bootstrap, CVaR, hedge effectiveness; attribution.py: Greek P&L
research/               methodology, pre-registration, experiment log, results, limitations, post-hoc validation
```

**Limitations** ([full list](research/limitations.md)): parametric surface, not a history of real quotes; hypothetical
expiries for off-calendar phases before 2022; S&P 500 total return in place of the fund's stock selection; 16 test
resets, so Sharpe CIs are wide.

**References:** Israelov & Klein (2016) *Risk and Return of Equity Index Collar Strategies* · Israelov (2019)
*Pathetic Protection* · Hoffstein, Faber & Braun (2020) *Rebalance Timing Luck* · Carr & Wu (2009) *Variance Risk Premiums*.

*Research artifact, not investment advice.*

## 9. v2 upgrade (2026-11): industry-grade checks

v1 above is unchanged and sealed. v2 adds tests that a buy-side reviewer would ask for. Pre-registration: `research/preregistration_v2.md` (hash `11f656cd0a6f`, committed before any v2 test). Full numbers, generated from `results/v2/tables`: `research/results_v2.md`. Evidence: `research/evidence_v2.md`. Log: `research/experiment_log_v2.md`.

**Prior art, said plainly.** Reset-day timing luck in costless put-spread collars was already published by Braun, Hoffstein, Israelov and Nze Ndong (2023). This project is a free-data replication on one named fund family, plus the extensions below.

**Timing and costs.** Strikes and fills are set at the reset-day 16:00 close using data up to that close, held to the next reset. Every option trade pays the v1 half-spread; no commissions or market impact; capacity is not modelled. Choices use 2011-2019 only; 2020-2026 is labelled `seen period (v1 reported it)`.

| Test | Verdict | Number |
|---|---|---|
| H1 GJR-GARCH beats VIX3M as the vol input | **Not supported** (VIX3M is better) | QLIKE gap -0.083, CI [-0.127, -0.043], 691 origins, validation 2017-19 |
| H2 best phase or ladder in the 168-collar family is overfit | **Not supported** | PBO 0.38 (needs > 0.5); deflated Sharpe of best 0.99 |
| H3 past Hawkes crash intensity at the reset predicts collar vs beta-matched return | **Not supported** | NW t 0.68 (needs > 2) |

What else v2 found (descriptive): QuantLib agrees with the Black-76 pricer to machine precision; the historical chain-based spread comparison has unresolved timestamp and data-authorization issues and cannot establish that modeled costs are conservative; 4x the v1 spread cuts the baseline collar by about 2.3 pp a year but does not narrow the spread between reset days; conformal 90% intervals on the pricer's call-cap error cover 0.90 of 48 N-PORT quarters across the three sister funds (seen period); fund size is large relative to listed open interest at the put strikes (one snapshot). The Sharpes near 1 are the 2011-2019 equity bull market, not skill.

**Forward test.** `python scripts/v2/forward.py --refresh` logs the phase-0 collar, the 3-tranche ladder and the JHEQX fund from 2026-11. Earliest read 2027-11.

Reproduce v2: `pip install -e ".[v2,dev]"`, then `python scripts/v2/{h1_vol,h2_family,h3_hawkes,pricing_checks,conformal_nport,make_results_v2}.py` (needs the git-ignored `data/`).

## Execution-timing and cost diagnostics (2026-12-01)

An exploratory extension compares the original same-close decision with strikes fixed at the previous close and filled at the next close. `decision_lag=1` uses only the previous observation for strike selection. Optional `commission_points` and `impact_bps` charge each option leg; impact is a scenario, not an estimate of actual execution or capacity. The default remains the original model.

Run `python scripts/rigor_diagnostics.py` after preparing `data/interim/market.parquet` as described above. The output is `results/rigor/execution_sensitivity.json`: six combinations of decision lag and assumed impact, 10 rolls and 630 daily observations in the previously examined 2010–2012 sample. These are sensitivity checks, not new out-of-sample performance results. Spread assumptions are recorded in the output.

The daily data cannot reconstruct intraday strike selection, VWAP fills or settlement opening quotations. Commissions and impact are illustrative; capacity is not estimated. See [the audit](research/rigor_evidence.md) for the evidence and outstanding checks. `python -m pytest -q` includes regression tests for lagged decisions, explicit costs and prior-bar boundaries.

## Settlement and accounting rigor (2026-12-01)

Cboe prohibits automated extraction of its delayed quote dashboard. The legacy chain script now reads local authorized files only; the prior snapshot’s acquisition authorization has not been verified. See the [data terms audit](research/industry_rigor_2026-12-01.md#data-terms-and-round-two-notes).

The optional `settlement_prices` input separates cash settlement from the execution/marking price. It is a sensitivity mechanism, not an observed settlement series or Cboe CLLZ replication. `tests/test_lifecycle_independent.py` checks two-roll expiry accounting against a separate cash-payoff identity, future settlement isolation, invalid inputs and numerical integration of Black prices. Existing defaults and historical files are unchanged.

Run `PYTHONPATH=src:qcore/src python scripts/settlement_stress.py` (PowerShell: `$env:PYTHONPATH='src;qcore/src'`) using the local market cache. [Methods, SEC mapping, source access, stress and limitations](research/industry_rigor_2026-12-01.md); machine-readable [results](results/rigor/settlement_stress.json).

### Chain validation correction

The original [historical post-hoc report](research/posthoc_validation.md) and its results are preserved for provenance, but its 0.71-vol-point error and chain-based accuracy claims are **invalidated as validation**: the old script used the latest market row rather than selecting the snapshot date, and the archived result lacks the timestamp and market-row provenance needed to establish alignment. The cached file has `last_trade_time` of `25-09-2026 16:14:59` with no timezone and no separately recorded snapshot timestamp. This does not prove the original rows were mismatched. Acquisition authorization remains unverified. No corrected historical result has been computed.

For a future authorized local JSON, `data.snapshot_as_of` and `data.last_trade_time` must be independently sourced ISO timestamps with explicit offsets; the snapshot must be after 16:00 New York time, not in the future, and share a New York date with the last trade. The market index must have exactly one same-date daily close. Results are written under `results/rigor/chain_validation/`, not over historical outputs. A snapshot timestamp and a last-trade time alone do not verify individual quote timestamps, quote freshness, VIX publication time, or execution quality.
