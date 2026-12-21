
# Global Monetary Policy, Oil Prices, and Indonesian Rupiah Dynamics

**A Short-Run Time-Series Analysis (2011–2025)**

[![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-In%20Development-orange.svg)]()

## Overview

This repository contains a reproducible quantitative research project
examining the short-run statistical associations between global
macroeconomic indicators and Indonesian Rupiah exchange rate dynamics.

The study focuses on the relationship between changes in the Federal
Funds Effective Rate, movements in Brent crude oil prices, and the
USD/IDR exchange rate over the January 2011–December 2025 period.

The project combines time-series data processing, econometric modeling,
statistical hypothesis testing, volatility analysis, and interactive
visualization within a structured Python research workflow.

## Research Objectives

The primary objectives are to:

1. Examine the short-run association between Federal Funds Effective
   Rate changes and USD/IDR exchange rate returns.
2. Investigate the association between Brent crude oil price changes
   and USD/IDR exchange rate returns.
3. Evaluate the joint statistical association of both global
   macroeconomic indicators with USD/IDR returns.
4. Describe the evolution of USD/IDR exchange rate volatility
   throughout the study period.

## Research Questions

| ID | Research Question |
|---|---|
| RQ1 | What is the short-run association between changes in the Federal Funds Effective Rate and USD/IDR returns? |
| RQ2 | What is the short-run association between Brent crude oil price changes and USD/IDR returns? |
| RQ3 | Are the two global indicators jointly associated with USD/IDR returns? |
| RQ4 | How does USD/IDR exchange rate volatility evolve over the 2011–2025 period? |

## Research Scope

| Component | Specification |
|---|---|
| Research domain | Financial econometrics and macroeconomic analysis |
| Geographic focus | Indonesia |
| Exchange rate | USD/IDR |
| External indicators | Federal Funds Effective Rate and Brent crude oil prices |
| Study period | January 2011 – December 2025 |
| Target frequency | Monthly |
| Target observations | 180, subject to data availability and alignment |
| Analytical focus | Short-run statistical association |

The research is designed around association-based interpretation.
The estimated relationships will not be presented as causal effects.

## Data Sources

The project identifies the following candidate data sources:

| Variable | Candidate Source | Series |
|---|---|---|
| USD/IDR exchange rate | Bank for International Settlements (BIS) | M.ID.IDR.E |
| Federal Funds Effective Rate | Federal Reserve Bank of St. Louis (FRED) | FEDFUNDS |
| Brent crude oil prices | U.S. Energy Information Administration / FRED | Brent series |

Data frequency, measurement definitions, coverage, and aggregation
compatibility will be assessed before the final analytical dataset
is established.

In particular, the exchange rate series must be evaluated carefully
to ensure that its measurement convention is consistent with the
monthly-average frequency used by the external indicators.

See the data documentation for further details.

## Methodological Framework

The planned analytical workflow includes:

1. Data acquisition and source documentation.
2. Data validation and frequency alignment.
3. Data cleaning and transformation.
4. Descriptive statistical analysis.
5. Stationarity assessment.
6. Short-run dynamic regression modeling.
7. Information-criterion-based lag selection.
8. Statistical hypothesis testing.
9. Model diagnostic evaluation.
10. USD/IDR rolling volatility analysis.

The maximum candidate lag order is three monthly lags, with the
final specification determined through the documented model-selection
procedure.

Statistical significance will be evaluated using a 5% significance
level. Economic magnitude and model limitations will also be discussed.

## Technology Stack

| Category | Tools |
|---|---|
| Programming language | Python |
| Data processing | pandas, NumPy |
| Scientific computing | SciPy |
| Econometric analysis | statsmodels |
| Data acquisition | requests |
| Configuration | PyYAML |
| Model serialization | joblib |
| Static visualization | Matplotlib |
| Interactive visualization | Plotly |
| Dashboard | Streamlit |
| Testing | pytest |
| Code quality | Ruff |
| Research reporting | Quarto |
| Version control | Git and GitHub |

## Project Structure

```text
rupiah-macro-research/
├── .github/
├── .streamlit/
├── config/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── exports/
│   └── metadata/
├── docs/
├── logs/
├── notebooks/
├── outputs/
│   ├── runs/
│   ├── latest/
│   └── published/
├── reports/
├── scripts/
├── src/
│   └── rupiah_research/
├── dashboard/
├── tests/
├── .gitignore
├── CITATION.cff
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── README.md
├── requirements.txt
└── pyproject.toml
```

## Reproducibility

Reproducibility is a central design principle of this project.

The planned research workflow will maintain:

- Documented data sources and retrieval metadata.
- Explicit data validation and transformation procedures.
- Version-controlled source code and configurations.
- Reproducible analytical pipeline execution.
- Research run snapshots and execution metadata.
- Machine-readable CSV and JSON outputs.
- Serialized econometric model artifacts.
- Automated testing and code-quality checks.

Local research snapshots will be retained separately from selected
outputs intended for publication.

## Dashboard

The planned Streamlit dashboard will contain five main sections:

1. Overview
2. Exchange Rate Dynamics
3. Econometric Analysis
4. Volatility Analysis
5. Research Report

The dashboard is designed to present precomputed research outputs
rather than independently execute the econometric modeling workflow.

## Repository Status

**Current status: Historical acquisition, preprocessing, and EDA implemented.**

The repository is being developed through phased implementation.
The preprocessing workflow is documented in
[Data Preprocessing and Frequency Alignment](docs/DATA_PREPROCESSING.md).
The EDA workflow is documented in
[Exploratory Data Analysis](docs/EXPLORATORY_DATA_ANALYSIS.md).
Analytical modeling, reporting, and dashboard deployment remain planned stages.

No empirical findings are claimed in this repository at this stage.

## License

This project is distributed under the MIT License.
See [LICENSE](LICENSE) for details.
