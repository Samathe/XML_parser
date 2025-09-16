from __future__ import annotations

import pandas as pd

from ecbfx.transform import fill_calendar_gaps, add_returns, add_rolling_stats


def _wide() -> pd.DataFrame:
	idx = pd.to_datetime(["2024-10-01", "2024-10-03"])  # gap on 10-02
	wide = pd.DataFrame({"USD": [1.04, 1.05], "JPY": [157.8, 158.2]}, index=idx)
	return wide


def test_fill_calendar_gaps_ffill() -> None:
	wide = _wide()
	full = fill_calendar_gaps(wide)
	assert pd.Timestamp("2024-10-02") in full.index
	assert full.loc["2024-10-02", "USD"] == 1.04


def test_add_returns_log() -> None:
	wide = fill_calendar_gaps(_wide())
	ret = add_returns(wide, use_log=True)
	assert "USD_logret" in ret.columns


def test_add_rolling_stats() -> None:
	wide = fill_calendar_gaps(_wide())
	stats = add_rolling_stats(wide, 7, 30)
	assert any(c.endswith("_ma7") for c in stats.columns)



