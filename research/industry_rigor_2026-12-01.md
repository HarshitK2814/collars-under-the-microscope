# P2 industry rigor — 2026-12-01

## Filing-to-code audit

Primary SEC facts, accessed 2026-12-01; existing extracted quotes and dates are recorded in [institutional methodology](institutional_methodology.md) and `sources/sec_excerpts.json`. The filing is a fund disclosure, not a complete trading rulebook.

| Filing and disclosed fact | Reconstruction and check |
|---|---|
| JPMorgan Trust I, 497K, accession **0001193125-25-261069**, filed 2025-11-03, prospectus 2025-11-01: long higher put, short lower put, short call; generally 5–20% downside band; quarterly calendar periods, at least quarterly resets; index or ETF options; call premiums substantially offset put spread. [SEC](https://www.sec.gov/Archives/edgar/data/1217286/000119312525261069/d92395d497k.htm) | `strategy.CollarSpec.rule` assumes 95%/80%, five-point rounding, a single call solving mid-price equality and equal notionals. `engine.calendar_resets` handles calendar choices. `test_collar_is_zero_cost_and_bounded`, `test_sister_fund_calendars` and payoff tests check mathematical behavior, not the manager's actual fills. |
| JPMorgan Trust I N-PORT-P, accession **0002071691-26-021121**, filed 2026-08-28, period 2026-06-30: holdings recorded in existing audit as 6180/5210/6865 SPX, equal 27,069 contracts, 2026-06-30 expiry. [SEC XML](https://www.sec.gov/Archives/edgar/data/1217286/000207169126021121/primary_doc.xml) | One snapshot supports approximate strike ratios and equal counts; it does not establish time of execution, target notional, model or all other periods. SEC XML could not be opened by the web reader in this pass; values are from the existing local extraction, not independently re-parsed here. |
| 2020 N-CSR, accession **0001193125-20-236339**, filed 2020-08-31: a holding is identified as European style. [SEC](https://www.sec.gov/Archives/edgar/data/1217286/000119312520236339/d899071dncsr.htm) | European pricing is an assumption for the modeled SPX legs, not proof all holdings always use the same contract. `test_black_price_against_lognormal_payoff_integration` independently integrates discounted payoff. |

The SEC does not disclose exact trading timestamps, bid/ask, intraday adjustments, proprietary decisions, complete costs or market capacity. Model a diversified index proxy and assume full notional; do not infer an exact fund replica. Data are not historical execution records.

## Sources consulted and decisions

| Free primary source and sections inspected | Decision and access limit |
|---|---|
| Cboe, [Zero-Cost Put Spread Collar Indices Methodology](https://cdn.cboe.com/api/global/us_indices/governance/Cboe_Zero-Cost_Put_Spread_Collar_Indices_Methodology.pdf), §§1–2, 3, accessed 2026-12-01, full PDF. | CLLZ is monthly, 97.5%/95%, AM SOQ, with bid/ask based call selection and possibly two calls. It is distinct from the fund-style quarterly reconstruction. A separate settlement input allows hypothetical basis stress, not an SOQ reconstruction. |
| Israelov & Klein (2016), [Risk and Return of Equity Index Collar Strategies](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/Risk-and-Return.pdf?sc_lang=en), full paper, introduction, exposure decomposition and downside/upside beta, accessed 2026-12-01. | Compare with a contemporaneous reset-delta stock/T-bill benchmark; zero initial premium does not imply zero economic cost. Our frictionless benchmark is an approximation, not their exact method. |
| Braun, Hoffstein, Israelov & Nze Ndong (2023), [The Hidden Cost in Costless Put-Spread Collars](https://ssrn.com/abstract=4336419), abstract record; SSRN returned 403. A [paper-text mirror](https://www.scribd.com/document/623693956/SSRN-id4336419) exposed the introduction, implementation, decomposition and conclusion; accessed 2026-12-01. | Quarterly schedule dispersion and delta/vega changes were already studied. Do not claim novelty or generalize the paper's statistics to our data; mirror is secondary hosting of primary text, not a verified complete PDF. |
| Bühler, Gonon, Teichmann & Wood (2019), [Deep Hedging](https://arxiv.org/html/1802.03042), §§2–3 and 5, full text accessible, accessed 2026-12-01. | Adapted decisions, holdings and transaction costs are required. Neural hedging deferred: no trustworthy historical option execution or clean untouched evaluation is available; this is not a deep-hedging implementation. |

## Settlement and cost stress

Run `scripts/settlement_stress.py` with the README environment. The 2010-06-30 to 2012-12-31 window has 10 opened collars. Strikes are decided on the **prior close**, and model fills/marks use the **roll close**. At every expiry, hypothetical settlement is close × 0.99, 1.00 or 1.01 while the equity mark stays at close; this is a deliberately repeated one-sided scenario, not an empirical distribution, actual SPX settlement or a strategy instruction. Fills include modeled volatility half-spread, 0.01 index points per leg and 0 or 5 bps of spot per leg. No settlement fee; capacity unestimated. The beta benchmark is frictionless. All dates are previously seen.

| Settlement shock | Impact per leg | Terminal model NAV | Frictionless beta benchmark NAV |
|---:|---:|---:|---:|
| -1% | 0 / 5 bps | 1.3009 / 1.2816 | 1.1909 |
| 0% | 0 / 5 bps | 1.2113 / 1.1933 | 1.1909 |
| +1% | 0 / 5 bps | 1.1270 / 1.1103 | 1.1909 |

This stress exposes model sensitivity, not expected P&L or a fair estimate of execution quality. NAVs are simulated, not realized. There is no measured impact, market depth, SOQ history, intraday order sequence, fee schedule, dividends at settlement, taxes, financing of option premium or capacity estimate. The benchmark is reset-delta matched with daily constant-weight returns, not a cost-matched tradeable portfolio. No Sharpe is reported. Historical preregistration and results remain frozen.

## Accounting scope

Cash settlement uses the explicit expiry price only for option intrinsic values; the underlying retains its normal open/close mark. The next collar trades at its normal execution bar. Default behavior remains unchanged. The two-roll independent test reconciles signed option cash payoff and opening premium in a no-dividend example, including different expiry and underlying prices and per-leg costs. It does not validate all dividend, financing, AM-open or intraday lifecycle conventions.

## Data terms and round-two notes

Cboe's [delayed quotes dashboard](https://www.cboe.com/data/quotes/all/options), inspected 2026-12-01, prohibits automated downloading of delayed quote tables. The legacy `validate_real_chain.py` downloaded an endpoint automatically; this pass removed that network request and retained local-file parsing only. The old snapshot's acquisition authorization was not established here; historical chain comparisons remain recorded as historical work, not newly verified evidence or an endorsement of its collection. Automated forward snapshots in the earlier workspace plan are blocked pending an expressly permitted source or permission. No dashboard data were extracted in this pass.

Chujoy, Seth & Chantarajirawong (2016), [Use of Option Strategies](https://cdn.cboe.com/resources/education/research_publications/research-paper.pdf), p. 5 strategy definitions, inspected via the round-two notes; full PDF accessible. Its 102/100/96 example is distinct from the 95/80 fund-style construction. [OIC put/call parity](https://www.optionseducation.org/advancedconcepts/put-call-parity), parity explanation inspected 2026-12-01, supports the existing parity fixture; ETF options with early exercise need separate treatment. Neither source supplies execution or capacity evidence.

## Review correction: snapshot timing (2026-12-01)

The original chain validation selected the last market row irrespective of snapshot date. The preserved 2026-09-25 result does not record which market row was used or an explicit timezone-aware snapshot timestamp; the cached chain has only `last_trade_time` formatted `25-09-2026 16:14:59` without a timezone. Its 0.71 vol-point error and accuracy conclusions are therefore invalidated as validation, not proved numerically wrong. Provenance and acquisition permission remain unverified. No historical results were overwritten or rerun.

The revised script requires explicit offset-aware snapshot and trade timestamps, rejects future and pre-close snapshots, selects the matching New York calendar date, and writes new results separately. These checks do not establish quote-level freshness or exact availability time for every market input. An authorized, timestamped chain and verified contemporaneous inputs are needed for a new comparison. Sister-fund NAV differences cannot be causally assigned to timing: the funds may differ in holdings, fees and implementation.
