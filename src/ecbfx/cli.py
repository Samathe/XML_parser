from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import click
import pandas as pd

from .io_xml import parse_ecb_xml, to_wide
from .transform import ensure_tidy_dtypes, fill_calendar_gaps, add_returns, add_rolling_stats
from .convert import convert_ccy_to_eur, convert_eur_to_ccy, cross_rate, get_rate_on


@click.group()
def cli() -> None:
	"""ECB FX analytics CLI."""


@cli.command()
@click.option("--xml", "xml_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), required=True)
def parse(xml_path: Path, out_path: Path) -> None:
	"""Parse eurofxref-hist.xml to Parquet (tidy)."""
	df = parse_ecb_xml(xml_path)
	df = ensure_tidy_dtypes(df)
	out_path.parent.mkdir(parents=True, exist_ok=True)
	df.to_parquet(out_path, index=False)
	click.echo(f"Wrote tidy parquet: {out_path}")


def _load_parquet_or_xml(path: Path) -> pd.DataFrame:
	if path.suffix.lower() in {".parquet"}:
		return pd.read_parquet(path)
	if path.suffix.lower() in {".xml"}:
		return ensure_tidy_dtypes(parse_ecb_xml(path))
	raise click.UsageError("Provide a .parquet produced by parse, or the .xml file")


@cli.command()
@click.option("--data", "data_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--format", "fmt", type=click.Choice(["csv", "parquet"]), default="csv")
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), required=True)
def export(data_path: Path, fmt: str, out_path: Path) -> None:
	"""Export tidy data pivoted to wide format by currency."""
	df = _load_parquet_or_xml(data_path)
	wide = to_wide(df)
	wide = fill_calendar_gaps(wide)
	out_path.parent.mkdir(parents=True, exist_ok=True)
	if fmt == "csv":
		wide.to_csv(out_path, index=True)
	else:
		wide.to_parquet(out_path, index=True)
	click.echo(f"Wrote wide {fmt}: {out_path}")


@cli.command()
@click.option("--data", "data_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--amount", type=float, required=True)
@click.option("--from", "from_ccy", type=str, required=True)
@click.option("--to", "to_ccy", type=str, required=True)
@click.option("--on", "on_date", type=str, required=True, help="YYYY-MM-DD")
def convert(data_path: Path, amount: float, from_ccy: str, to_ccy: str, on_date: str) -> None:
	"""Convert amount between currencies using ECB EUR-base rates."""
	df = _load_parquet_or_xml(data_path)
	wide = fill_calendar_gaps(to_wide(df))
	idx = pd.to_datetime(on_date)
	rate = cross_rate(wide, from_ccy.upper(), to_ccy.upper(), idx)
	result = amount * rate
	click.echo(f"{amount:.4f} {from_ccy.upper()} -> {result:.4f} {to_ccy.upper()} @ {idx.date()} (rate {rate:.6f})")


@cli.command()
@click.option("--data", "data_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--ccy", type=str, required=True)
@click.option("--window", type=int, default=30)
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), required=False)
def kpis(data_path: Path, ccy: str, window: int, out_path: Optional[Path]) -> None:
	"""Compute rolling KPIs (MA7/MA30, volatility) for a currency."""
	df = _load_parquet_or_xml(data_path)
	wide = fill_calendar_gaps(to_wide(df))
	ser = wide[ccy.upper()]
	ret = ser.pct_change()
	ma7 = ser.rolling(7, min_periods=1).mean()
	ma30 = ser.rolling(30, min_periods=1).mean()
	vol = ret.rolling(window, min_periods=2).std() * (252 ** 0.5)
	out = pd.DataFrame({"rate": ser, "ma7": ma7, "ma30": ma30, f"vol{window}": vol})
	if out_path:
		out_path.parent.mkdir(parents=True, exist_ok=True)
		out.to_csv(out_path, index=True)
		click.echo(f"Wrote KPIs to {out_path}")
	else:
		click.echo(out.tail(10).to_string())


@cli.command()
@click.option("--data", "data_path", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--ccy", type=str, required=True)
@click.option("--threshold", type=float, default=2.0, help="Percent threshold")
def alert(data_path: Path, ccy: str, threshold: float) -> None:
	"""Print recent spikes where abs daily % change exceeds threshold."""
	df = _load_parquet_or_xml(data_path)
	wide = fill_calendar_gaps(to_wide(df))
	ser = wide[ccy.upper()]
	chg = ser.pct_change() * 100
	spikes = chg[chg.abs() >= threshold].dropna().sort_index()
	if spikes.empty:
		click.echo("No spikes found above threshold.")
		return
	click.echo(spikes.tail(20).to_string(header=False))


if __name__ == "__main__":
	cli()



