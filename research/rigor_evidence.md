# P2 rigor first pass — 2026-12-01

Base: main, 7899b9e; clean before changes. Existing history is seen.

| Evidence | Access depth | Gap and decision |
|---|---|---|
| [Buehler et al., Deep Hedging](https://arxiv.org/pdf/1802.03042), 2018 | Full PDF accessible; sections 2 and 5 inspected, not all proofs | Adapted decisions and explicit friction accounting matter before neural policies. Add lagged decisions and cost stress; defer deep hedging. |
| [Cboe Collar methodology](https://cdn.cboe.com/resources/indices/governance/Cboe_Collar_Indices_Methodology.pdf) | Full PDF; construction, rebalance and accounting sections inspected | Strike determination precedes VWAP; SOQ differs from daily open. Daily close fills remain a proxy. |

- `engine.run`: opt-in decision_lag=1 selects strikes on t-1 close, fills/marks at t close. Existing defaults preserved for reproducibility, not endorsed as executable.
- Extra costs: absolute option quantity × (commission in index points + spot × impact bps / 10000). Settlement has no extra fee. Neither impact nor capacity is estimated.
- Reject first-row open fills (previously indexed the final surface row), invalid costs, unordered rolls and duplicate market dates.
- `scripts/rigor_diagnostics.py`: six lag/impact scenarios on seen 2010–2012 history, calibrated surface, fixed spread; writes only `results/rigor/execution_sensitivity.json`. In-sample/exploratory; no untouched test claim.
- Verify from repo: `$env:PYTHONPATH='src;qcore/src'; & '../.venv-rigor/Scripts/python.exe' -m pytest -q`: **29 passed**. Includes lagged strike invariance, exact flat-market cost accounting, first-bar rejection, existing finite-difference Greeks/parity and QuantLib checks.
- Environment: workspace `.venv-rigor`, dependency versions in `.plans/research-rigor-environment.lock.txt`; read-only dependency path to existing quant-v2 site-packages. This isolates interpreter/configuration, not installed dependency storage. No packages changed in quant-v2.
- Still missing: intraday quotes/SOQ, empirical impact/capacity, surface uncertainty calibration, executable pre-close orders, independent lifecycle reconciliation. No historical results or preregistrations rewritten.
