
# Data Dictionary

## 1. Purpose

This document defines the variables used in the
Rupiah Macro Research project.

It provides a consistent reference for variable names,
definitions, measurement units, transformations, and
analytical roles.

Variable definitions remain subject to verification
against the final selected source series.

## 2. Source Variables

| Variable | Description | Candidate Series | Source |
|---|---|---|---|
| `usd_idr` | USD/IDR exchange rate | CCUSMA02IDM618N | OECD/FRED |
| `fed_funds_rate` | Federal Funds Effective Rate | FEDFUNDS | FRED |
| `brent_price` | Brent crude oil price | DCOILBRENTEU | EIA/FRED |

## 3. Variable Definitions

### 3.1 USD/IDR Exchange Rate

| Attribute | Definition |
|---|---|
| Internal name | `usd_idr` |
| Description | Indonesian Rupiah per US Dollar |
| Measurement unit | IDR per USD |
| Analytical role | Dependent variable |
| Frequency | Monthly average |
| Candidate transformation | Logarithmic return |

The exchange rate quotation convention must be verified
before interpreting coefficient directions.

### 3.2 Federal Funds Effective Rate

| Attribute | Definition |
|---|---|
| Internal name | `fed_funds_rate` |
| Description | Federal Funds Effective Rate |
| Measurement unit | Percent per annum |
| Analytical role | Explanatory variable |
| Candidate series | FEDFUNDS |
| Candidate transformation | First difference |

### 3.3 Brent Crude Oil Price

| Attribute | Definition |
|---|---|
| Internal name | `brent_price` |
| Description | Brent crude oil price |
| Measurement unit | USD per barrel |
| Analytical role | Explanatory variable |
| Candidate series | DCOILBRENTEU |
| Candidate transformation | Logarithmic change |

## 4. Derived Variables

The following variables are planned for analytical
use. Their final definitions depend on source validation
and stationarity assessment.

| Variable | Description | Candidate Calculation |
|---|---|---|
| `usd_idr_return` | USD/IDR log return | 100 × difference of log exchange rate |
| `fed_funds_change` | Change in federal funds rate, percentage points | First difference of the rate |
| `brent_log_change` | Brent log change | 100 × difference of log Brent price |
| `usd_idr_volatility_3m` | Three-month rolling volatility | Three-month rolling standard deviation of USD/IDR log returns |

## 5. Date Index

| Attribute | Specification |
|---|---|
| Index name | `date` |
| Data type | Datetime |
| Target frequency | Monthly |
| Expected period | 2011-01 to 2025-12 |
| Expected observations | 180 |

The final dataset must contain a unique, consistently
ordered monthly date index.

## 6. Data Quality Requirements

All analytical variables must satisfy the following:

- Numeric values where appropriate.
- Valid date observations.
- No duplicate monthly index entries.
- Documented missing observations.
- Consistent measurement units.
- Verified source definitions.
- Explicit transformation history.

## 7. Proposed Analytical Dataset Schema

| Column | Expected Type | Description |
|---|---|---|
| `date` | datetime | Monthly observation date |
| `usd_idr` | float | USD/IDR exchange rate |
| `fed_funds_rate` | float | Federal Funds Effective Rate |
| `brent_price` | float | Brent crude oil price |
| `usd_idr_return` | float | Derived exchange rate return |
| `fed_funds_change` | float | Derived interest-rate change |
| `brent_log_change` | float | Derived Brent price change |

Step 18 writes these columns to `monthly_data.csv` in calendar order.
The first month has missing derived values. A missing level also makes
its own and the following month's change missing. No values are filled.
Nonpositive exchange rates and Brent prices are rejected before logarithms
are calculated. Three-month volatility remains a later analysis.

## 8. Naming Conventions

The project uses:

- Lowercase variable names.
- Snake_case naming.
- Descriptive and unambiguous identifiers.
- Explicit units in documentation.
- Consistent naming between analytical code and outputs.

## 9. Versioning

Changes to variable definitions, source identifiers,
measurement conventions, or transformations must be
documented and version-controlled.
