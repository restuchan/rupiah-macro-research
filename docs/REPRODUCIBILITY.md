
# Research Reproducibility

## 1. Purpose

This document establishes the reproducibility standards for
the Rupiah Macro Research project.

The objective is to ensure that data acquisition, preparation,
econometric analysis, and reporting procedures can be
re-executed and independently inspected.

## 2. Reproducibility Principles

The project follows these principles:

- Transparent data provenance.
- Explicit transformation procedures.
- Version-controlled source code.
- Documented software dependencies.
- Consistent research configurations.
- Traceable execution metadata.
- Reproducible statistical procedures.
- Separation of source data and analytical outputs.

## 3. Software Environment

| Component | Specification |
|---|---|
| Programming language | Python |
| Supported versions | Python 3.12 and 3.13 |
| Environment management | Python virtual environment |
| Dependency specification | requirements.txt |
| Development dependencies | requirements-dev.txt |
| Package configuration | pyproject.toml |

Dependencies should be installed using the documented
requirements files.

The actual package versions used in a research execution
should be recorded in the run metadata.

## 4. Repository Configuration

Research configuration files will be maintained separately
from source code.

The `config/` directory will contain the configuration
required for data acquisition, transformations, model
specifications, and reporting.

Configuration changes must be version-controlled.

Sensitive credentials must never be committed to the
repository.

## 5. Data Provenance

Each dataset must be traceable to its original provider.

Data acquisition metadata should record:

- Provider.
- Series identifier.
- Source URL.
- Retrieval timestamp.
- Requested date range.
- Original frequency.
- Measurement unit.
- Transformation history.
- Validation results.

Raw source data and processed analytical data must remain
separate.

## 6. Research Execution

The planned research pipeline will be accessible through
a Python module and Makefile commands.

A research execution should follow these stages:

1. Acquire source data.
2. Validate source data.
3. Align observation frequencies.
4. Clean and transform variables.
5. Conduct descriptive analysis.
6. Assess stationarity.
7. Estimate econometric models.
8. Perform hypothesis tests.
9. Evaluate model diagnostics.
10. Generate research outputs.

The exact commands will be documented when the pipeline
implementation is completed.

## 7. Research Run Snapshots

Each execution will generate a separate research snapshot.

The planned directory convention is:

`outputs/runs/run_<timestamp>/`

A snapshot may contain:

- Run metadata.
- Data validation results.
- Analytical datasets.
- Descriptive statistics.
- Regression results.
- Hypothesis testing results.
- Diagnostic results.
- Volatility analysis.
- Figures and tables.
- Serialized model artifacts.

Historical snapshots will be retained locally.

## 8. Metadata Requirements

Each research run should record:

- Unique run identifier.
- Execution timestamp.
- Git commit hash.
- Python version.
- Dependency versions.
- Configuration snapshot.
- Data-source metadata.
- Data observation count.
- Selected transformations.
- Selected model specification.
- Model-selection criterion.
- Execution status.

## 9. Model Artifact Management

The project will preserve both machine-readable
research results and serialized model artifacts.

The planned serialization library is joblib.

Model artifacts must be accompanied by metadata
describing the model specification, variables,
training observations, and software environment.

Serialized objects should only be loaded from trusted
project-generated sources.

## 10. Output Formats

The research workflow will support:

| Format | Purpose |
|---|---|
| CSV | Tabular analytical datasets |
| JSON | Structured results and metadata |
| PDF | Formal research report |
| HTML | Interactive digital report |
| Serialized artifacts | Econometric model preservation |

## 11. Publication Policy

Local research snapshots will not automatically be
published.

Selected outputs may be placed in `outputs/published/`
after review.

Publication decisions must consider:

- Data-provider redistribution conditions.
- Research reproducibility.
- Output completeness.
- Documentation quality.
- Sensitive information.
- Consistency with the corresponding source-code version.

## 12. Version Control

The `main` branch will contain stable project changes.

Feature branches will be used for substantial development
work.

Changes should be committed using clear and descriptive
commit messages.

Research outputs should be traceable to the source-code
revision that generated them.

## 13. Limitations

Exact reproducibility may be affected by:

- Revisions to historical source data.
- Changes in external data-provider endpoints.
- Dependency updates.
- Numerical differences across software environments.
- Availability of historical observations.

Such limitations should be documented rather than
silently ignored.
