# Historical Dataset Storage

## 1. Overview

This document describes the local storage architecture for historical macroeconomic datasets used in the Rupiah Macro Research project.

The storage system preserves acquired datasets as timestamped snapshots. Each snapshot contains the raw observations retrieved from the configured data sources and a metadata manifest describing the acquisition output.

The system is designed to support reproducibility, historical data retention, and transparent research workflows.

## 2. Storage Architecture

Historical datasets are stored locally using the following directory structure:

```text
data/
├── raw/
│   └── fred/
│       └── snapshots/
│           └── YYYYMMDDTHHMMSSffffffZ/
│               ├── usd_idr.csv
│               ├── federal_funds_rate.csv
│               ├── brent_crude_oil.csv
│               └── metadata.json
│
└── processed/
```

Each acquisition run creates a new snapshot directory.

Existing snapshots are preserved and are not overwritten by subsequent acquisition runs.

## 3. Dataset Files

Each snapshot contains three CSV datasets:

| File | Description |
|---|---|
| `usd_idr.csv` | Monthly average USD/IDR exchange rate |
| `federal_funds_rate.csv` | Monthly Federal Funds Effective Rate |
| `brent_crude_oil.csv` | Monthly average Brent crude oil price |

Each CSV file contains the following columns:

| Column | Description |
|---|---|
| `date` | Monthly observation date |
| `value` | Observed numerical value |
| `series_id` | Original source series identifier |

The datasets retain their original measurement units.

## 4. Snapshot Metadata

Every snapshot includes a `metadata.json` manifest.

The manifest records:

- Snapshot identifier.
- Snapshot creation timestamp in UTC.
- Storage format.
- Dataset filenames.
- Observation counts.
- Source series identifiers.
- First and last observation dates.
- Additional acquisition metadata.

This information supports dataset traceability and validation.

## 5. Snapshot Naming Convention

Snapshot directories use the following UTC timestamp convention:

`YYYYMMDDTHHMMSSffffffZ`

The timestamp includes microsecond precision to reduce the risk of directory-name collisions.

Each acquisition creates a distinct snapshot rather than modifying an existing one.

## 6. Data Retention Policy

The project uses a local snapshot retention policy.

- All historical snapshots are retained.
- Existing snapshots are never automatically overwritten.
- Raw datasets remain separate from processed analytical datasets.
- Local research data is excluded from Git version control.
- Code, configuration, and documentation remain version-controlled.

Selected publication-ready research outputs may be stored separately under `outputs/published/`.

## 7. Acquisition Workflow

Run the following command from the project root:

```powershell
python scripts/acquire_fred_snapshot.py
```

The workflow:

1. Loads the project configuration.
2. Retrieves the three configured FRED series.
3. Stores each dataset as a CSV file.
4. Generates the snapshot metadata manifest.
5. Creates a new timestamped snapshot directory.

## 8. Snapshot Validation

To validate the latest stored snapshot, run:

```powershell
python scripts/validate_snapshot.py
```

The validation process checks:

- Required dataset files.
- Metadata availability and structure.
- Required CSV columns.
- Valid observation dates and numerical values.
- Duplicate dates.
- Chronological ordering.
- Series identifier consistency.
- Observation count consistency.

A successful validation returns a `PASS` status.

## 9. Reproducibility Considerations

Snapshots preserve the exact dataset observations acquired during a particular run.

However, retrieving the same historical series at a later date may produce revised or updated observations from the original provider.

Therefore, historical snapshots should be retained as acquisition records and should not be silently replaced.

The metadata manifest provides the information needed to identify and inspect each stored dataset version.

Processed datasets are written to unique directories under `data/processed/`.
See [Data Preprocessing and Frequency Alignment](DATA_PREPROCESSING.md) for
the command, output schema, and quality metadata.
