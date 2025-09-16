from __future__ import annotations

import numpy as np
import pandas as pd


def rolling_volatility(returns: pd.Series, window: int = 30, trading_days: int = 252) -> pd.Series:
	"""Annualized rolling volatility from daily returns (log or simple)."""
	vol = returns.rolling(window, min_periods=max(2, window // 3)).std()
	return vol * np.sqrt(trading_days)


def max_drawdown(series: pd.Series) -> pd.Series:
	"""Compute running max drawdown of a price/rate series."""
	roll_max = series.cummax()
	dd = (series / roll_max) - 1.0
	return dd


def correlation_matrix(wide_returns: pd.DataFrame, window: int | None = None) -> pd.DataFrame:
	"""Correlation matrix over full sample or rolling window if provided."""
	if window is None:
		return wide_returns.corr()
	return wide_returns.rolling(window).corr().dropna()


