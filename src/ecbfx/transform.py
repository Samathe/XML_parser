from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np
import pandas as pd


def ensure_tidy_dtypes(df: pd.DataFrame) -> pd.DataFrame:
	"""Return a copy with normalized dtypes and sorted rows."""
	out = df.copy()
	out["date"] = pd.to_datetime(out["date"]).dt.tz_localize(None)
	out["currency"] = out["currency"].astype("string")
	out["rate_eur_base"] = pd.to_numeric(out["rate_eur_base"], errors="coerce")
	out = out.dropna(subset=["rate_eur_base"]).sort_values(["date", "currency"]).reset_index(drop=True)
	return out


def fill_calendar_gaps(wide: pd.DataFrame, method: str = "ffill") -> pd.DataFrame:
	"""Reindex to daily calendar and fill gaps (weekends/holidays)."""
	if not isinstance(wide.index, pd.DatetimeIndex):
		wide = wide.copy()
		wide.index = pd.to_datetime(wide.index)
	full_index = pd.date_range(wide.index.min(), wide.index.max(), freq="D")
	wide_full = wide.reindex(full_index)
	if method:
		wide_full = wide_full.fillna(method=method)
	return wide_full


def add_returns(wide: pd.DataFrame, use_log: bool = True) -> pd.DataFrame:
	"""Compute daily returns per currency on wide rate matrix.

	If use_log, returns are log differences; else percent change.
	"""
	if use_log:
		ret = np.log(wide / wide.shift(1))
		ret.columns = pd.Index([f"{c}_logret" for c in wide.columns])
	else:
		ret = wide.pct_change()
		ret.columns = pd.Index([f"{c}_pct" for c in wide.columns])
	return ret


def add_rolling_stats(
	wide: pd.DataFrame,
	window_short: int = 7,
	window_long: int = 30,
) -> pd.DataFrame:
	"""Compute rolling mean and std for each currency."""
	roll_mean_short = wide.rolling(window_short, min_periods=1).mean()
	roll_mean_short.columns = [f"{c}_ma{window_short}" for c in wide.columns]
	roll_mean_long = wide.rolling(window_long, min_periods=1).mean()
	roll_mean_long.columns = [f"{c}_ma{window_long}" for c in wide.columns]
	roll_std_long = wide.rolling(window_long, min_periods=2).std()
	roll_std_long.columns = [f"{c}_vol{window_long}" for c in wide.columns]
	return pd.concat([roll_mean_short, roll_mean_long, roll_std_long], axis=1)


