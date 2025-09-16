from __future__ import annotations

from pathlib import Path

import pandas as pd

from ecbfx.io_xml import parse_ecb_xml, to_wide


SAMPLE = """
<Envelope>
  <Cube>
    <Cube time="2024-10-02">
      <Cube currency="USD" rate="1.0500"/>
      <Cube currency="JPY" rate="158.20"/>
    </Cube>
    <Cube time="2024-10-01">
      <Cube currency="USD" rate="1.0450"/>
    </Cube>
  </Cube>
</Envelope>
""".strip()


def test_parse_xml(tmp_path: Path) -> None:
	file = tmp_path / "sample.xml"
	file.write_text(SAMPLE, encoding="utf-8")
	df = parse_ecb_xml(file)
	assert set(df.columns) == {"date", "currency", "rate_eur_base"}
	assert len(df) == 3
	assert pd.api.types.is_datetime64_any_dtype(df["date"])  # type: ignore[arg-type]


def test_to_wide(tmp_path: Path) -> None:
	file = tmp_path / "sample.xml"
	file.write_text(SAMPLE, encoding="utf-8")
	df = parse_ecb_xml(file)
	wide = to_wide(df)
	assert "USD" in wide.columns and "JPY" in wide.columns
	assert pd.Timestamp("2024-10-02") in wide.index



