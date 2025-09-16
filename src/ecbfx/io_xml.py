from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

import pandas as pd
from lxml import etree


@dataclass(frozen=True)
class ParsedRate:
	date: pd.Timestamp
	currency: str
	rate_eur_base: float


def _iter_rates_from_xml_tree(root: etree._Element) -> Iterable[ParsedRate]:
	"""Iterate ECB rates, robust to namespaces by using local-name() in XPath."""
	# Find all Cube nodes with a time attribute, regardless of namespace
	for time_node in root.xpath('.//*[local-name()="Cube" and @time]'):
		date_attr = time_node.attrib.get("time")
		if not date_attr:
			continue
		try:
			date_val = pd.to_datetime(date_attr, format="%Y-%m-%d", utc=False)
		except Exception:
			continue
		# Child cubes with currency/rate
		for rate_node in time_node.xpath('./*[local-name()="Cube"]'):
			cur = rate_node.attrib.get("currency")
			rate_str = rate_node.attrib.get("rate")
			if not cur or not rate_str:
				continue
			try:
				rate = float(rate_str)
			except Exception:
				continue
			yield ParsedRate(date=pd.Timestamp(date_val.date()), currency=cur, rate_eur_base=rate)


def parse_ecb_xml(xml_path: str | Path) -> pd.DataFrame:
	"""Parse ECB eurofxref XML into a tidy DataFrame.

	Columns: date (datetime64[ns]), currency (str), rate_eur_base (float)
	"""
	path = Path(xml_path)
	if not path.exists():
		raise FileNotFoundError(f"XML file not found: {path}")
	parser = etree.XMLParser(remove_comments=True, recover=True)
	root = etree.parse(str(path), parser=parser).getroot()
	rates: List[ParsedRate] = list(_iter_rates_from_xml_tree(root))
	if not rates:
		raise ValueError("No FX rates parsed from XML. Check file integrity.")
	df = pd.DataFrame([r.__dict__ for r in rates])
	# Normalize dtypes and sort
	df["currency"] = df["currency"].astype("string")
	df["rate_eur_base"] = pd.to_numeric(df["rate_eur_base"], errors="coerce")
	df = df.dropna(subset=["rate_eur_base"])  # drop invalid nodes
	df = df.sort_values(["date", "currency"]).reset_index(drop=True)
	return df


def to_wide(df_tidy: pd.DataFrame) -> pd.DataFrame:
	"""Pivot tidy rates to wide format (dates index, currencies as columns)."""
	required_cols = {"date", "currency", "rate_eur_base"}
	missing = required_cols - set(df_tidy.columns)
	if missing:
		raise ValueError(f"Missing columns for pivot: {missing}")
	wide = df_tidy.pivot(index="date", columns="currency", values="rate_eur_base").sort_index()
	wide.index = pd.to_datetime(wide.index)
	return wide


