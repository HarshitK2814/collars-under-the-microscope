"""Exploratory daily execution sensitivity; never overwrites frozen results."""
import json
from pathlib import Path

import pandas as pd
import yaml

from collars.engine import quarter_ends, run
from collars.strategy import CollarSpec
from collars.surface import SurfaceParams

root = Path(__file__).resolve().parents[1]
market = pd.read_parquet(root / 'data/interim/market.parquet').loc['2010':'2012']
p = SurfaceParams.from_dict(yaml.safe_load((root / 'configs/surface.yaml').read_text()))
rolls = quarter_ends(market.index, '2010-04', '2012-12')
rows = []
for lag in (0, 1):
    for impact in (0., 1., 5.):
        res = run(market, rolls, CollarSpec().rule, p, decision_lag=lag,
                  commission_points=.01, impact_bps=impact)
        ret = res.nav.pct_change().dropna()
        rows.append(dict(decision_lag=lag, impact_bps=impact, commission_points=.01,
                         terminal_nav=float(res.nav.iloc[-1]), rolls=len(res.rolls),
                         observations=len(ret), worst_day=float(ret.min()),
                         es05=float(ret[ret <= ret.quantile(.05)].mean()),
                         max_drawdown=float((res.nav / res.nav.cummax() - 1).min())))
out = root / 'results/rigor'
out.mkdir(exist_ok=True)
(out / 'execution_sensitivity.json').write_text(json.dumps({
    'status': 'exploratory seen-history diagnostic; not a performance claim',
    'window': ['2010-04', '2012-12'], 'capacity': 'not estimated; impact is an assumed stress',
    'spread': p.h, 'rows': rows}, indent=2) + '\n')
