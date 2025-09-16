from __future__ import annotations

from typing import Optional

import pandas as pd


def get_rate_on(wide: pd.DataFrame, currency: str, on: pd.Timestamp) -> float:
	"""Return EUR->currency rate for a given date (exact or last available before)."""
	if currency not in wide.columns:
		raise KeyError(f"Currency not found: {currency}")
	idx = pd.to_datetime(on)
	if idx in wide.index:
		val = wide.at[idx, currency]
	else:
		# use last available before date
		prior = wide.loc[:idx, currency].dropna()
		if prior.empty:
			raise KeyError(f"No rate available on or before {idx.date()} for {currency}")
		val = prior.iloc[-1]
	return float(val)


def convert_eur_to_ccy(amount_eur: float, rate_eur_to_ccy: float) -> float:
	return float(amount_eur) * float(rate_eur_to_ccy)


def convert_ccy_to_eur(amount_ccy: float, rate_eur_to_ccy: float) -> float:
	return float(amount_ccy) / float(rate_eur_to_ccy)


def cross_rate(wide: pd.DataFrame, from_ccy: str, to_ccy: str, on: pd.Timestamp) -> float:
	"""Return implied cross rate from_ccy->to_ccy via EUR base.

	If EUR is involved, this reduces correctly.
	"""
	if from_ccy == to_ccy:
		return 1.0
	if from_ccy == "EUR":
		return get_rate_on(wide, to_ccy, on)
	if to_ccy == "EUR":
		return 1.0 / get_rate_on(wide, from_ccy, on)
	rate_to = get_rate_on(wide, to_ccy, on)
	rate_from = get_rate_on(wide, from_ccy, on)
	return float(rate_to / rate_from)


