from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from ecbfx.io_xml import parse_ecb_xml, to_wide
from ecbfx.transform import ensure_tidy_dtypes, fill_calendar_gaps


@st.cache_data(show_spinner=False)
def load_data(path: str | Path) -> pd.DataFrame:
	path = Path(path)
	if path.suffix.lower() == ".parquet":
		return pd.read_parquet(path)
	return ensure_tidy_dtypes(parse_ecb_xml(path))


def main() -> None:
	st.set_page_config(page_title="ECB FX Analytics", layout="wide")
	st.title("ECB FX Analytics")
	st.caption("EUR base rates from ECB eurofxref-hist.xml")

	data_file = st.sidebar.text_input("Data file (.parquet or .xml)", value="data/eurofxref-hist.xml")
	try:
		df = load_data(data_file)
	except Exception as e:
		st.error(f"Failed to load: {e}")
		st.stop()

	wide = fill_calendar_gaps(to_wide(df))
	currencies = sorted(list(wide.columns))

	col_sel, col_window = st.columns([2, 1])
	with col_sel:
		ccy = st.selectbox("Currency", currencies, index=currencies.index("USD") if "USD" in currencies else 0)
		ccy2 = st.selectbox("Compare with", ["(none)"] + currencies, index=0)
	with col_window:
		win = st.number_input("Rolling window (days)", min_value=5, max_value=120, value=30, step=5)

	ser = wide[ccy]
	ret = ser.pct_change()
	ma7 = ser.rolling(7, min_periods=1).mean()
	ma30 = ser.rolling(30, min_periods=1).mean()
	vol = ret.rolling(int(win), min_periods=2).std() * np.sqrt(252)

	st.subheader(f"{ccy} rate and moving averages")
	plot_df = pd.DataFrame({"rate": ser, "MA7": ma7, "MA30": ma30})
	st.line_chart(plot_df)

	st.subheader("Volatility (annualized)")
	st.line_chart(vol.rename(f"{ccy} vol({int(win)})"))

	if ccy2 != "(none)":
		st.subheader(f"Comparison: {ccy} vs {ccy2}")
		comp = wide[[ccy, ccy2]].rename(columns={ccy: f"{ccy}", ccy2: f"{ccy2}"})
		st.line_chart(comp)

	st.subheader("Top movers (last 5 business days)")
	chg = wide.pct_change().tail(5).iloc[-1].sort_values(key=lambda s: s.abs(), ascending=False)
	st.dataframe(chg.head(10).rename("pct_change").to_frame().style.format({"pct_change": "{:.2%}"}))

	corr = wide.pct_change().corr()
	st.subheader("Correlation matrix (returns)")
	st.dataframe(corr.style.background_gradient(cmap="RdBu", axis=None))


if __name__ == "__main__":
	main()


