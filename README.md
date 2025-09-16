# ECB FX Analytics

Parse the European Central Bank historical FX XML (EUR base) and deliver a small, production-style analytics toolkit: CLI utilities, pandas transformations, and a Streamlit dashboard.

Data: ECB eurofxref-hist.xml (EUR base). Source: https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.xml

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Place the XML at `data/eurofxref-hist.xml`.

```bash
# Parse XML -> Parquet (tidy long format)
python -m ecbfx.cli parse --xml data/eurofxref-hist.xml --out data/fx.parquet

# Export wide CSV (dates x currencies)
python -m ecbfx.cli export --data data/fx.parquet --format csv --out data/fx_wide.csv

# Conversion (supports cross-rates via EUR)
python -m ecbfx.cli convert --data data/fx.parquet --amount 150 --from EUR --to USD --on 2024-10-02

# KPIs for a currency
python -m ecbfx.cli kpis --data data/fx.parquet --ccy USD --window 30 --out reports/usd_kpis.csv

# Alerts: absolute daily % change >= threshold
python -m ecbfx.cli alert --data data/fx.parquet --ccy USD --threshold 2.0

# Run Streamlit app
streamlit run src/ecbfx/app.py
```

## Features
- Parse XML to tidy DataFrame: `date`, `currency`, `rate_eur_base`
- Pivot to wide format, fill calendar gaps (ffill)
- Returns, moving averages (7, 30), rolling volatility
- Correlations and comparison charts in app
- Simple alerts for large daily moves

## Repo layout
```
ecb-fx-analytics/
  src/ecbfx/
    __init__.py
    io_xml.py
    transform.py
    analytics.py
    convert.py
    cli.py
    app.py
  tests/
    test_io_xml.py
    test_transform.py
    test_convert.py
  data/
  notebooks/
    01-exploration.ipynb
  .github/workflows/ci.yml
  requirements.txt
  Dockerfile
  README.md
  LICENSE
  pyproject.toml
```

## Data reference
- ECB Historical FX XML: https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.xml
- ECB Daily FX XML: https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml

## Testing
```bash
pytest -q
```

## License
MIT

## CV blurb
Built a production-style FX analytics toolkit from the ECB’s historical XML reference rates: parsed XML to tidy pandas tables, exposed a Click CLI for conversion/KPIs/alerts, and shipped a Streamlit dashboard with trends, moving averages, volatility, and correlations. Includes tests, Dockerfile, and CI for reproducible analytics.



