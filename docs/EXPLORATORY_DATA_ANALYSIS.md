# Exploratory Data Analysis

## Purpose and execution

Step 19 summarizes the levels and candidate changes produced by Step 18.
Select a retained processed run containing `monthly_data.csv` and
`quality.json`. From the repository root, run

```powershell
python scripts/run_eda.py data/processed/run_<run_id>
```

The optional `--output-root` argument selects a different research run parent.
The default is `outputs/runs/`. Each execution creates a unique directory
and retains prior runs. Input datasets remain unchanged.

## Outputs

Each research run contains an `eda/` directory with

- `tables/` containing descriptive statistics, distribution summaries,
  Pearson and Spearman matrices, pair counts, and missing-data summaries.
- `tables/missing_data_details.json` containing missing dates, causes,
  and consecutive intervals by variable.
- `figures/` containing static PNGs for levels, monthly changes,
  change distributions, and Pearson correlations.
- `report.md` summarizing coverage, distributions, and associations.
- `configuration.yaml` and `metadata.json` recording settings, input hashes,
  source and processed run identifiers, software versions, Git state,
  execution time, and output paths.

## Statistical conventions

Statistics cover all six level and change variables. Each variable uses its
available observations. Standard deviation uses `ddof=1`. Quartiles use
pandas' linear interpolation. Skewness and excess kurtosis use pandas'
sample-adjusted estimators. Undefined moments for constant series or
insufficient samples are recorded as missing.

Potential outliers fall outside the first and third quartiles by more than
the configured multiple of the interquartile range. The summary records their
dates. A zero interquartile range can flag values away from the median,
particularly for rate changes. All observations remain in the analysis.

Correlations use the three change variables and pairwise complete months.
The pair-count matrix records each coefficient's sample size. Spearman
correlation uses ranks with ties handled by average rank. Constant pairs
and pairs with fewer than two observations have undefined correlations.

The retained Federal Funds levels use at most two decimal places. Floating-point
subtraction can split equal decimal changes into distinct values. For Spearman
correlation only, the analytical copy of `fed_funds_change` is rounded to two
decimal places before ranking. Pearson uses the original stored values.
USD/IDR returns and Brent changes are never rounded for ranking. Pair counts
use the same nonmissing observations for both methods.

## Input validation

The pipeline requires the Step 18 run and snapshot identifiers, creation time,
calendar and alignment policy, source definitions and units, source file hashes,
manifest hash, transformations, and missingness counts. It checks their
consistency with the processed CSV. Hash formats are checked for source
artifacts; the raw files need not be present to run EDA.

Each derived series is checked against its documented formula and the missing
positions implied by differencing. The configured absolute and relative
tolerances apply to numerical comparisons. Inconsistent values or unexpected
missing changes stop the run. Inputs are never repaired.

The initial difference is expected to be missing. Missing levels can also
propagate into changes in the same and following month. Other missing
changes are marked as unexpected. No values are imputed, and time-series
plots retain gaps.

## Interpretation

Positive USD/IDR returns indicate rupiah depreciation against the US dollar.
Federal Funds changes are measured in percentage points. USD/IDR and Brent
log changes are scaled by 100. Correlations describe contemporaneous
associations. Serial dependence, outliers, and changes in economic conditions
can affect their interpretation. Observed rate changes do not isolate
unexpected monetary policy shocks.

Levels may have common trends. The primary correlation tables therefore
use changes. Stationarity testing, lag selection, joint significance tests,
and rolling volatility analysis remain later stages. The figures support
inspection of periods of changing dispersion.
