"""Descriptive statistics for aligned monthly research data."""

import numpy as np
import pandas as pd

LEVELS = ("usd_idr", "fed_funds_rate", "brent_price")
CHANGES = ("usd_idr_return", "fed_funds_change", "brent_log_change")
VARIABLES = LEVELS + CHANGES
CHANGE_LEVELS = dict(zip(CHANGES, LEVELS, strict=True))
SPEARMAN_DECIMAL_PLACES = {"fed_funds_change": 2}


def descriptive_statistics(data: pd.DataFrame) -> pd.DataFrame:
    """Summarize each variable independently using sample standard deviations."""
    rows = []
    for name in VARIABLES:
        values = data[name].dropna()
        rows.append(
            {
                "variable": name,
                "count": len(values),
                "missing": len(data) - len(values),
                "mean": values.mean(),
                "median": values.median(),
                "std": values.std(ddof=1),
                "min": values.min(),
                "max": values.max(),
            }
        )
    return pd.DataFrame(rows).set_index("variable")


def distribution_summary(data: pd.DataFrame, multiplier: float = 1.5) -> pd.DataFrame:
    """Summarize distributions and flag observations outside the IQR fences."""
    if not np.isfinite(multiplier) or multiplier <= 0:
        raise ValueError("The IQR multiplier must be positive and finite.")
    rows = []
    for name in VARIABLES:
        values = data[name].dropna()
        q1, median, q3 = values.quantile([0.25, 0.5, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - multiplier * iqr, q3 + multiplier * iqr
        flags = values[(values < lower) | (values > upper)]
        variable = values.nunique() > 1
        rows.append(
            {
                "variable": name,
                "count": len(values),
                "q25": q1,
                "median": median,
                "q75": q3,
                "iqr": iqr,
                "skewness": values.skew() if variable and len(values) >= 3 else np.nan,
                "excess_kurtosis": values.kurt()
                if variable and len(values) >= 4
                else np.nan,
                "lower_fence": lower,
                "upper_fence": upper,
                "potential_outliers": len(flags),
                "outlier_dates": "|".join(str(date.date()) for date in flags.index),
                "min_date": str(values.idxmin().date()) if len(values) else "",
                "max_date": str(values.idxmax().date()) if len(values) else "",
            }
        )
    return pd.DataFrame(rows).set_index("variable")


def correlation_tables(
    data: pd.DataFrame,
    spearman_decimal_places: dict[str, int] | None = None,
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """Calculate pairwise correlations and the corresponding sample sizes."""
    selected = data.loc[:, list(CHANGES)]
    counts = selected.notna().astype("int64").T @ selected.notna().astype("int64")
    matrices = {}
    precision = (
        SPEARMAN_DECIMAL_PLACES
        if spearman_decimal_places is None
        else spearman_decimal_places
    )
    if precision != SPEARMAN_DECIMAL_PLACES:
        raise ValueError("Unsupported Spearman precision policy.")
    for method in ("pearson", "spearman"):
        analytical = selected.copy()
        if method == "spearman":
            for name, decimals in precision.items():
                analytical[name] = analytical[name].round(decimals)
        matrix = pd.DataFrame(np.nan, index=CHANGES, columns=CHANGES)
        for left in CHANGES:
            for right in CHANGES:
                pair = analytical[[left, right]].dropna()
                if (
                    len(pair) >= 2
                    and pair.iloc[:, 0].nunique() > 1
                    and pair.iloc[:, 1].nunique() > 1
                ):
                    matrix.loc[left, right] = pair.iloc[:, 0].corr(
                        pair.iloc[:, 1], method=method
                    )
        matrices[method] = matrix
    return matrices, counts


def missing_data_summary(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Classify missing changes using their underlying monthly level inputs."""
    rows = []
    details = {}
    for name in VARIABLES:
        missing = data[name].isna()
        causes = {}
        for position, date in enumerate(data.index):
            if not missing.iloc[position]:
                continue
            if name in LEVELS:
                cause = "level_gap"
            elif position == 0:
                cause = "initial_difference"
            else:
                level = data[CHANGE_LEVELS[name]]
                cause = (
                    "propagated_gap"
                    if pd.isna(level.iloc[position])
                    or pd.isna(level.iloc[position - 1])
                    else "unexpected_missing"
                )
            causes[date.strftime("%Y-%m-%d")] = cause
        counts = pd.Series(list(causes.values()), dtype="object").value_counts()
        rows.append(
            {
                "variable": name,
                "expected": len(data),
                "valid": int((~missing).sum()),
                "missing": int(missing.sum()),
                "missing_percent": 100 * missing.mean() if len(data) else np.nan,
                "initial_difference": int(counts.get("initial_difference", 0)),
                "level_gap": int(counts.get("level_gap", 0)),
                "propagated_gap": int(counts.get("propagated_gap", 0)),
                "unexpected_missing": int(counts.get("unexpected_missing", 0)),
            }
        )
        intervals = []
        positions = np.flatnonzero(missing.to_numpy())
        for group in np.split(positions, np.flatnonzero(np.diff(positions) != 1) + 1):
            if len(group):
                intervals.append(
                    {
                        "start": data.index[group[0]].strftime("%Y-%m-%d"),
                        "end": data.index[group[-1]].strftime("%Y-%m-%d"),
                        "months": len(group),
                    }
                )
        details[name] = {"dates": causes, "intervals": intervals}
    return pd.DataFrame(rows).set_index("variable"), details
