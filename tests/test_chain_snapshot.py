import importlib.util
from pathlib import Path

import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location('chain_validation', Path(__file__).resolve().parents[1] / 'scripts/validate_real_chain.py')
chain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)

NOW = pd.Timestamp('2026-10-01T00:00:00Z')


def data(snapshot='2026-09-25T16:15:00-04:00', trade='2026-09-25T16:14:00-04:00'):
    return {'snapshot_as_of': snapshot, 'last_trade_time': trade}


def test_snapshot_selects_same_date_even_with_later_market_rows():
    market = pd.DataFrame({'r': [1, 2, 3]}, index=pd.to_datetime(['2026-09-24', '2026-09-25', '2026-09-28']))
    timestamp = chain.validate_snapshot_time(data(), NOW)
    assert market.iloc[chain.market_row_for_snapshot(market, timestamp)].r == 2
    with pytest.raises(ValueError, match='no matching'):
        chain.market_row_for_snapshot(market.drop(pd.Timestamp('2026-09-25')), timestamp)


@pytest.mark.parametrize('record', [
    {},
    data(snapshot='2026-09-25'),
    data(snapshot='2026-09-25T16:15:00'),
    data(trade='25-09-2026 16:14:59'),
    data(snapshot='2026-09-25T15:59:59-04:00', trade='2026-09-25T15:59:00-04:00'),
    data(snapshot='2026-10-02T16:15:00-04:00'),
    data(trade='2026-09-25T16:16:00-04:00'),
    data(trade='2026-09-24T16:00:00-04:00'),
])
def test_rejects_ambiguous_future_or_preclose_timestamps(record):
    with pytest.raises(ValueError):
        chain.validate_snapshot_time(record, NOW)


def test_snapshot_uses_eastern_date_not_utc_date():
    timestamp = chain.validate_snapshot_time(data('2026-09-26T00:15:00Z', '2026-09-25T20:14:00Z'), NOW)
    market = pd.DataFrame(index=pd.to_datetime(['2026-09-25', '2026-09-28']))
    assert chain.market_row_for_snapshot(market, timestamp) == 0


@pytest.mark.parametrize('index', [
    pd.to_datetime(['2026-09-25', '2026-09-25']),
    pd.to_datetime(['2026-09-28', '2026-09-25']),
    pd.to_datetime(['2026-09-25 16:00']),
    pd.to_datetime(['2026-09-25'], utc=True),
])
def test_rejects_ambiguous_market_index(index):
    with pytest.raises(ValueError, match='market index'):
        chain.market_row_for_snapshot(pd.DataFrame(index=index), chain.validate_snapshot_time(data(), NOW))
