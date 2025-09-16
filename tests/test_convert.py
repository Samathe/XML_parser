from __future__ import annotations

import pandas as pd

from ecbfx.convert import cross_rate, convert_ccy_to_eur, convert_eur_to_ccy


def _wide() -> pd.DataFrame:
	idx = pd.to_datetime(["2024-10-01", "2024-10-02"])  # daily
	wide = pd.DataFrame({"USD": [1.04, 1.05], "JPY": [157.8, 158.2]}, index=idx)
	return wide


def test_cross_rate() -> None:
	wide = _wide()
	rate = cross_rate(wide, "USD", "JPY", pd.Timestamp("2024-10-02"))
	assert abs(rate - (158.2 / 1.05)) < 1e-9


def test_amount_conversions() -> None:
	rate = 1.05
	assert convert_eur_to_ccy(100, rate) == 105
	assert convert_ccy_to_eur(105, rate) == 100



