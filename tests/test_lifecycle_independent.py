import numpy as np
import pandas as pd
import pytest
from scipy.integrate import quad
from scipy.stats import norm

from collars.engine import Leg, run
from collars.pricing import price
from collars.surface import SurfaceParams
from test_rigor_execution import sample


def test_black_price_against_lognormal_payoff_integration():
    f, k, t, r, vol = 103., 97., .7, .03, .31
    for kind in ('put', 'call'):
        def integrand(z):
            terminal = f * np.exp(-.5 * vol**2 * t + vol * np.sqrt(t) * z)
            payoff = max(k - terminal, 0) if kind == 'put' else max(terminal - k, 0)
            return payoff * norm.pdf(z)
        expected = np.exp(-r*t) * quad(integrand, -10, 10, epsabs=1e-9, points=[(np.log(k/f)+.5*vol**2*t)/(vol*np.sqrt(t))])[0]
        assert price(f, k, t, r, vol, kind) == pytest.approx(expected, abs=1e-7)


@pytest.mark.parametrize('settle', [70., 85., 100., 120.])
def test_two_rolls_reconcile_to_independent_cash_payoff(settle):
    m = sample()
    dates = list(m.index[[1, 4, 7]])
    m.loc[dates[1], 'spx'] = 110.
    m.loc[dates[2], 'spx'] = 90.
    rule = lambda q: [Leg('put', 95., 1), Leg('put', 80., -1), Leg('call', 105., -1)]
    settlements = pd.Series([settle, 115.], index=dates[1:])
    result = run(m, dates, rule, SurfaceParams(h=0), settlement_prices=settlements,
                 commission_points=.1, impact_bps=2)
    def payoff(s):
        return max(95-s, 0) - max(80-s, 0) - max(s-105, 0)
    # Independent terminal cash ledger: equity plus cash-settled option payoff,
    # divided by equity plus independently integrated premium and costs; reset reinvests the entire NAV.
    expected = 1.
    for j in range(2):
        start, end = m.loc[dates[j], 'spx'], m.loc[dates[j+1], 'spx']
        tau = (dates[j+1] - dates[j]).days / 365
        def independent_option(kind, strike):
            x = np.log(strike / start) / np.sqrt(tau)
            sigma = max(.90 * .20 - .10*x + .02*x*x, .03)
            z_k = (np.log(strike/start) + .5*sigma*sigma*tau) / (sigma*np.sqrt(tau))
            def integrand(z):
                terminal = start * np.exp(-.5*sigma*sigma*tau + sigma*np.sqrt(tau)*z)
                intrinsic = max(strike-terminal, 0) if kind == 'put' else max(terminal-strike, 0)
                return intrinsic * norm.pdf(z)
            return quad(integrand, -10, 10, points=[z_k] if -10 < z_k < 10 else None,
                        epsabs=1e-10)[0]
        premium = (independent_option('put', 95.) - independent_option('put', 80.)
                   - independent_option('call', 105.))
        costs = 3 * (.1 + start * 2 / 10000)
        expected_fill = premium + costs
        assert result.rolls.iloc[j].net_fill == pytest.approx(expected_fill, abs=1e-8)
        expected *= (end + payoff(settlements.iloc[j])) / (start + expected_fill)
    assert result.nav.iloc[-1] == pytest.approx(expected, rel=1e-12)


def test_settlement_override_no_future_information_and_validation():
    m = sample()
    dates = list(m.index[[1, 4, 7]])
    rule = lambda q: [Leg('put', 105., 1)]
    a = pd.Series([100., 100.], index=dates[1:])
    b = a.copy(); b.iloc[-1] = 80.
    x = run(m, dates, rule, SurfaceParams(h=0), settlement_prices=a)
    y = run(m, dates, rule, SurfaceParams(h=0), settlement_prices=b)
    pd.testing.assert_series_equal(x.nav.iloc[:-1], y.nav.iloc[:-1])
    assert x.nav.iloc[-1] != y.nav.iloc[-1]
    for invalid in (pd.Series([100.], index=dates[1:2]), pd.Series([100., np.nan], index=dates[1:])):
        with pytest.raises(ValueError, match='settlement'):
            run(m, dates, rule, SurfaceParams(), settlement_prices=invalid)
