"""Seen-history settlement and assumed-cost stresses; not observed executions."""
import json
from pathlib import Path
import pandas as pd
import yaml
from collars.engine import quarter_ends, run
from collars.strategy import CollarSpec, beta_matched
from collars.surface import SurfaceParams

root = Path(__file__).resolve().parents[1]
market = pd.read_parquet(root / 'data/interim/market.parquet').loc['2010':'2012']
p = SurfaceParams.from_dict(yaml.safe_load((root / 'configs/surface.yaml').read_text()))
rolls = quarter_ends(market.index, '2010-04', '2012-12')
rows = []
for shock in (-.01, 0., .01):
    for impact in (0., 5.):
        settlement = market.loc[rolls[1:], 'spx'] * (1 + shock)
        res = run(market, rolls, CollarSpec().rule, p, decision_lag=1,
                  commission_points=.01, impact_bps=impact, settlement_prices=settlement)
        bench = beta_matched(market, res.rolls, res.nav.index)
        rows.append({'settlement_shock_fraction': shock, 'impact_bps_per_leg': impact,
                     'terminal_nav': float(res.nav.iloc[-1]),
                     'beta_matched_terminal_nav': float(bench.iloc[-1]),
                     'rolls_opened': len(res.rolls)})
out = {'status': 'exploratory, previously seen history; simulated model NAV',
       'window': [str(rolls[0].date()), str(rolls[-1].date())],
       'assumptions': 'prior close strikes, close model fills; settlement shock every expiry; fixed 0.01 index points per leg plus assumed impact; no settlement fee; no measured capacity; benchmark frictionless',
       'rows': rows}
(root / 'results/rigor/settlement_stress.json').write_text(json.dumps(out, indent=2) + '\n')
