import numpy as np
import pandas as pd
import pytest

from collars.engine import Leg, run
from collars.surface import SurfaceParams


def sample():
    idx = pd.bdate_range('2020-01-01', periods=8)
    m = pd.DataFrame({'spx': 100., 'spx_open': 100., 'div': 0., 'r': 0., 'q': 0.}, index=idx)
    for c in ['vix9d', 'vix', 'vix3m', 'vix6m', 'vix1y']:
        m[c] = .2
    return m


def test_lagged_strike_ignores_fill_bar_spot():
    m = sample()
    rolls = list(m.index[[1, 4, 7]])
    rule = lambda q: [Leg('put', q.S * .95, 1)]
    a = run(m, rolls, rule, SurfaceParams(h=0), decision_lag=1)
    m.loc[rolls[0], 'spx'] = 120
    b = run(m, rolls, rule, SurfaceParams(h=0), decision_lag=1)
    assert a.rolls.iloc[0].K0 == b.rolls.iloc[0].K0 == 95
    assert b.rolls.iloc[0].decision_date == m.index[0]
    assert a.rolls.iloc[0].net_mid != b.rolls.iloc[0].net_mid


def test_flat_market_cost_accounting_and_monotonicity():
    m = sample()
    rolls = list(m.index[[1, 4, 7]])
    rule = lambda q: [Leg('call', 150., -2)]
    p = SurfaceParams(h=0)
    a = run(m, rolls, rule, p)
    b = run(m, rolls, rule, p, commission_points=.1, impact_bps=2)
    np.testing.assert_allclose(b.rolls.extra_cost, .24)
    assert b.nav.iloc[-1] < a.nav.iloc[-1]
    assert b.nav.iloc[-1] == pytest.approx((100 / 100.24) ** 2, abs=1e-9)


def test_open_at_first_bar_rejects_future_wraparound():
    m = sample()
    with pytest.raises(ValueError, match='preceding'):
        run(m, list(m.index[[0, 7]]), lambda q: [], SurfaceParams(), roll_at='open')


@pytest.mark.parametrize('cost', [-1, np.nan, np.inf])
def test_invalid_cost_rejected(cost):
    m = sample()
    with pytest.raises(ValueError, match='costs'):
        run(m, list(m.index[[1, 7]]), lambda q: [], SurfaceParams(), impact_bps=cost)
