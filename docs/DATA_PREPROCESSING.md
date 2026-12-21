# Data Preprocessing and Frequency Alignment

## Run preprocessing

Select a retained snapshot directory containing `metadata.json` and its three CSV
files. From the repository root, run

```powershell
python scripts/preprocess_snapshot.py data/raw/fred/snapshots/20261219T174418118239Z
```

The default output parent is `data/processed/`. An optional `--output-root`
selects another parent. Each execution creates a unique `run_<timestamp>_<id>`
directory containing `monthly_data.csv` and `quality.json`. Existing runs and
raw snapshots are left unchanged.

## Alignment and validation

The pipeline uses `config/data_sources.yaml` and `config/research.yaml`.
It validates the snapshot manifest and series IDs, checks the configured units
and monthly-average measurement definitions, and normalizes dates to the first
day of each month. Duplicate months, out-of-period observations, invalid
numeric values, infinities, and nonpositive exchange rates or Brent prices
are rejected. The calendar spans January 2011 through December 2025.

Missing months and missing values are preserved. The output includes all
180 calendar months, and quality metadata reports gaps for each series.
No interpolation or forward or backward filling is performed. The first
change is missing, and a gap also makes the next change missing.

Brent is acquired using FRED's monthly average aggregation. The stored series
is already monthly and is not aggregated again. Legacy snapshot manifests do
not include units or measurement definitions, so the pipeline checks the
configured source definitions and records that basis in the quality report.
These checks do not independently establish the provider's historical
measurement methodology.

## Transformations and provenance

The dataset contains the three levels and the candidate changes defined in
`config/research.yaml`.

| Column | Calculation |
|---|---|
| `usd_idr_return` | 100 × monthly difference of log IDR per USD |
| `fed_funds_change` | Monthly difference of the rate, in percentage points |
| `brent_log_change` | 100 × monthly difference of log Brent price |

The quality report records the snapshot ID, input file and manifest hashes,
series definitions, aggregation settings, missing counts, calendar settings,
and transformations. With complete levels, 180 months yield 179 changes per
series. Final modeling choices remain subject to stationarity assessment.
