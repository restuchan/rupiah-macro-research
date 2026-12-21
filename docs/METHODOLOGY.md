
# Research Methodology

## 1. Research Design

This project applies a quantitative time-series research design
to examine the short-run statistical associations between
global macroeconomic indicators and Indonesian Rupiah exchange
rate dynamics.

The analysis covers January 2011 through December 2025,
with a target monthly frequency.

The study focuses on association rather than causal
identification. Estimated relationships will therefore
be interpreted as conditional statistical associations.

## 2. Research Variables

### 2.1 Dependent Variable

The dependent variable is USD/IDR exchange rate dynamics.

The primary analytical measure will be constructed using
a transformation appropriate to the verified exchange rate
series and its measurement convention.

### 2.2 Explanatory Variables

Two global macroeconomic indicators are considered:

1. Changes in the Federal Funds Effective Rate.
2. Changes in Brent crude oil prices.

The transformations will be determined after inspecting
the final data and conducting stationarity assessments.

## 3. Research Questions

- RQ1: What is the short-run association between changes in
  the Federal Funds Effective Rate and USD/IDR returns?
- RQ2: What is the short-run association between Brent crude
  oil price changes and USD/IDR returns?
- RQ3: Are the two global indicators jointly associated with
  USD/IDR returns?
- RQ4: How does USD/IDR exchange rate volatility evolve
  over the study period?

## 4. Analytical Workflow

The research workflow consists of the following stages:

1. Data acquisition.
2. Source and measurement verification.
3. Data validation.
4. Frequency alignment.
5. Data cleaning.
6. Variable transformation.
7. Descriptive statistical analysis.
8. Stationarity assessment.
9. Dynamic regression estimation.
10. Hypothesis testing.
11. Model diagnostics.
12. Volatility analysis.
13. Research reporting.

## 5. Data Preparation and Transformation

All series must be converted into a consistent monthly
date index before modeling.

The transformation procedure will account for:

- Original frequency.
- Measurement convention.
- Variable units.
- Missing observations.
- Potential non-stationarity.

For the exchange rate and Brent price series, logarithmic
returns or other appropriate transformations will be
considered where supported by the data.

For the Federal Funds Effective Rate, changes in the rate
will be examined.

The final transformations will be documented and justified
rather than selected solely for convenience.

## 6. Descriptive Analysis

The Step 19 workflow and statistical conventions are documented in
[Exploratory Data Analysis](EXPLORATORY_DATA_ANALYSIS.md).
Spearman ranks use two-decimal Federal Funds changes to preserve decimal ties.
Pearson uses the stored values. The EDA workflow checks processed
transformations and provenance before calculating statistics.

Descriptive statistics will summarize the distribution
and behavior of the analytical variables.

The planned statistics include:

- Observation count.
- Mean.
- Median.
- Standard deviation.
- Minimum.
- Maximum.
- Selected distributional characteristics.

Time-series visualizations will be used to inspect
trends, movements, and notable periods.

Correlation analysis will provide an initial descriptive
assessment of linear relationships.

## 7. Stationarity Assessment

Stationarity will be evaluated before selecting the
final model specification.

The Augmented Dickey-Fuller (ADF) test will be considered
as a primary unit-root assessment.

The results will be interpreted alongside visual
inspection and the characteristics of each variable.

Any additional transformation required to achieve
a suitable modeling specification will be documented.

## 8. Dynamic Regression Framework

The study plans to estimate a short-run dynamic regression
model relating USD/IDR returns to changes in the Federal
Funds Effective Rate and Brent crude oil prices.

A general representation is:

\[
r_t = \alpha +
\sum_{i=1}^{p}\phi_i r_{t-i}
+
\sum_{j=0}^{q}\beta_j \Delta FFR_{t-j}
+
\sum_{k=0}^{s}\gamma_k \Delta Oil_{t-k}
+\varepsilon_t
\]

Where:

- \(r_t\) represents the selected USD/IDR return measure.
- \(\Delta FFR_t\) represents changes in the Federal Funds
  Effective Rate.
- \(\Delta Oil_t\) represents changes in Brent crude oil prices.
- \(\alpha\) is the intercept.
- \(\phi_i\), \(\beta_j\), and \(\gamma_k\) are estimated coefficients.
- \(\varepsilon_t\) is the error term.

The maximum candidate lag order is three monthly lags.
The final specification will be selected using the
Bayesian Information Criterion (BIC), subject to the
documented candidate model structure and data availability.

This specification is a research framework, not a claim
that a final model has already been estimated.

## 9. Hypothesis Testing

The significance level is set at:

\[
\alpha = 0.05
\]

The planned hypotheses include:

### RQ1: Federal Funds Effective Rate

Evaluate whether the relevant Federal Funds Effective Rate
change coefficients are statistically associated with
USD/IDR returns.

The directional expectation is positive, subject to
the defined exchange rate quotation convention.

### RQ2: Brent Crude Oil Prices

Evaluate whether Brent crude oil price changes are
statistically associated with USD/IDR returns.

A two-sided alternative hypothesis will be used.

### RQ3: Joint Statistical Association

A joint F-test will evaluate whether the selected
Federal Funds Effective Rate and Brent price coefficients
are jointly statistically significant.

Statistical significance will not be interpreted as
proof of causality.

## 10. Model Diagnostics

The estimated model will be evaluated using appropriate
diagnostic procedures.

Planned diagnostic areas include:

- Residual autocorrelation.
- Heteroskedasticity.
- Residual distribution.
- Model specification.
- Multicollinearity where relevant.

Diagnostic results and limitations will be reported
alongside the regression estimates.

## 11. Volatility Analysis

USD/IDR volatility will be examined descriptively using
a three-month rolling standard deviation of monthly
exchange rate log returns, provided the final data
definition supports this transformation.

The analysis will describe changes in volatility
over the study period.

This component is descriptive and does not constitute
a standalone volatility forecasting model.

## 12. Interpretation Principles

The analysis will distinguish between:

1. Statistical significance.
2. Economic magnitude.
3. Model diagnostics.
4. Research limitations.

The observed relationships may reflect other economic,
financial, and institutional factors not included in
the model.

The Federal Funds Effective Rate is not an unexpected
monetary policy shock measure. Consequently, the
analysis will not claim to identify causal monetary
policy effects.

## 13. Reproducibility

The research workflow is designed to support reproducible
execution through:

- Version-controlled source code.
- Documented data sources.
- Explicit transformation procedures.
- Configuration-driven execution.
- Automated testing.
- Research run snapshots.
- Machine-readable outputs.
- Serialized model artifacts.

All empirical findings will be generated from the
documented analytical pipeline.
