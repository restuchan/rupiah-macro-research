
# Data Sources and Data Documentation

## 1. Purpose

This document describes the candidate data sources, variables,
measurement conventions, and validation requirements for the
Rupiah Macro Research project.

The study examines the short-run statistical associations between
global macroeconomic indicators and Indonesian Rupiah exchange
rate dynamics over the January 2011–December 2025 period.

## 2. Study Period and Frequency

| Parameter | Specification |
|---|---|
| Start date | January 2011 |
| End date | December 2025 |
| Target frequency | Monthly |
| Expected observations | 180 |
| Base currency | USD |
| Quote currency | IDR |

The target dataset contains 180 monthly observations, provided that
all selected series have sufficient coverage and compatible
measurement conventions.

## 3. Candidate Data Sources

### 3.1 USD/IDR Exchange Rate

| Attribute | Description |
|---|---|
| Variable | USD/IDR exchange rate |
| Candidate provider | Bank for International Settlements (BIS) |
| Candidate series identifier | M.ID.IDR.E |
| Frequency | To be verified |
| Measurement convention | To be verified |
| Role | Dependent variable |

The exchange rate series represents the Indonesian Rupiah against
the US Dollar.

A critical validation requirement concerns the measurement
convention. The candidate BIS series is identified as an
end-of-period series. It must not be treated as a monthly-average
series without an appropriate and documented methodological basis.

An alternative monthly-average exchange rate series must be
investigated if consistent monthly-average alignment cannot be
established using the candidate BIS series.

### 3.2 Federal Funds Effective Rate

| Attribute | Description |
|---|---|
| Variable | Federal Funds Effective Rate |
| Provider | Federal Reserve Bank of St. Louis |
| Database | FRED |
| Candidate series identifier | FEDFUNDS |
| Frequency | Monthly |
| Role | Explanatory variable |

The Federal Funds Effective Rate represents the effective interest
rate in the US federal funds market.

The analysis will examine changes in the rate rather than
automatically interpreting the observed series as unexpected
monetary policy shocks.

Official series:
https://fred.stlouisfed.org/series/FEDFUNDS

### 3.3 Brent Crude Oil Prices

| Attribute | Description |
|---|---|
| Variable | Brent crude oil price |
| Candidate provider | U.S. Energy Information Administration / FRED |
| Candidate series identifier | DCOILBRENTEU |
| Original frequency | Daily |
| Intended analytical frequency | Monthly |
| Role | Explanatory variable |

The Brent crude oil price series will be converted to monthly
frequency using a documented aggregation procedure.

The aggregation method, treatment of missing observations,
measurement units, and data coverage must be verified before
the final dataset is locked.

Candidate official series:
https://fred.stlouisfed.org/series/DCOILBRENTEU

## 4. Data Frequency Alignment

The research design targets monthly-average alignment.

The following requirements apply:

1. All analytical variables must represent compatible monthly
   measurement periods.
2. Daily observations must be aggregated using a documented
   procedure when necessary.
3. End-of-period observations must not be mislabeled as
   monthly averages.
4. Missing observations must be identified and documented.
5. The final dataset must have a consistent monthly date index.
6. The final observation count must be reported after alignment.

The exchange rate measurement convention remains a research
validation gate.

No final analytical dataset should be approved until this
requirement has been resolved.

## 5. Data Validation Requirements

Each candidate series must be evaluated for:

- Source authenticity and retrieval accessibility.
- Historical coverage from January 2011 to December 2025.
- Frequency and measurement convention.
- Variable definition and measurement units.
- Missing and duplicate observations.
- Non-numeric and invalid values.
- Date-index consistency.
- Potential revisions to historical observations.

## 6. Data Storage Policy

The project separates source data, processed datasets,
metadata, and publication-ready outputs.

| Directory | Purpose |
|---|---|
| `data/raw/` | Locally retained source datasets |
| `data/processed/` | Locally retained cleaned datasets |
| `data/exports/` | Data exports |
| `data/metadata/` | Retrieval metadata and data documentation |
| `outputs/published/` | Selected publication-ready outputs |

Raw and processed datasets are not automatically included
in version control.

Publication of data must respect the relevant provider's
licensing and redistribution conditions.

## 7. Data Retrieval Metadata

Each acquisition run should record:

- Provider name.
- Series identifier.
- Retrieval timestamp.
- Requested date range.
- Original frequency.
- Original measurement unit.
- Source URL or endpoint.
- Observation count.
- Data transformation or aggregation applied.
- Validation status.

## 8. Source Selection Status

The series identifiers documented here are candidates.
Their final selection is subject to source inspection,
coverage verification, and frequency compatibility assessment.

The final analytical dataset must be accompanied by
a documented data-source decision.


### USD/IDR Exchange Rate

- Provider: Organisation for Economic Co-operation and Development (OECD)
- Distribution platform: Federal Reserve Economic Data (FRED)
- Series ID: CCUSMA02IDM618N
- Frequency: Monthly
- Measurement: Average of daily exchange rates
- Unit: Indonesian Rupiah per US Dollar
- Research period: January 2011 – December 2025
- Expected observations: 180

The series represents the monthly average of daily USD exchange
rates expressed in Indonesian Rupiah per US Dollar.

Source:
https://fred.stlouisfed.org/series/CCUSMA02IDM618N
