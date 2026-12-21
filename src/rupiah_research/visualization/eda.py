"""Static, noninteractive figures for exploratory research."""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from rupiah_research.analysis.eda_statistics import CHANGES, LEVELS

LABELS = {
    "usd_idr": "USD/IDR (IDR per USD)",
    "fed_funds_rate": "Federal Funds Rate (%)",
    "brent_price": "Brent (USD per barrel)",
    "usd_idr_return": "USD/IDR log return (×100)",
    "fed_funds_change": "Federal Funds change (percentage points)",
    "brent_log_change": "Brent log change (×100)",
}
TIME_LABELS = {
    **LABELS,
    "usd_idr_return": "USD/IDR return\n(×100 log)",
    "fed_funds_change": "Federal Funds change\n(percentage points)",
    "brent_log_change": "Brent change\n(×100 log)",
}


def _save(figure: Figure, path: Path, dpi: int) -> None:
    FigureCanvasAgg(figure)
    figure.savefig(path, dpi=dpi, format="png", bbox_inches="tight")
    figure.clear()


def plot_time_series(
    data: pd.DataFrame, variables: tuple[str, ...], path: Path, dpi: int
) -> None:
    """Plot aligned panels with gaps for missing observations."""
    figure = Figure(figsize=(10, 8), layout="constrained")
    figure.suptitle(
        "Monthly analytical changes"
        if variables == CHANGES
        else "Monthly macroeconomic levels"
    )
    axes = figure.subplots(len(variables), 1, sharex=True, squeeze=False)
    for axis, name in zip(axes[:, 0], variables, strict=True):
        axis.plot(data.index, data[name], color="#24577a", linewidth=1.2)
        axis.set_ylabel(TIME_LABELS[name], fontsize=10)
        axis.grid(alpha=0.22)
        if name in CHANGES:
            axis.axhline(0, color="#555555", linewidth=0.7)
    axes[-1, 0].set_xlabel("Month")
    _save(figure, path, dpi)


def plot_distributions(data: pd.DataFrame, path: Path, dpi: int) -> None:
    """Plot histograms of the analytical changes."""
    figure = Figure(figsize=(10, 4), layout="constrained")
    figure.suptitle("Distribution of monthly changes")
    axes = figure.subplots(1, len(CHANGES))
    for axis, name in zip(axes, CHANGES, strict=True):
        values = data[name].dropna()
        if not values.empty:
            axis.hist(values, bins="auto", color="#397d8c", edgecolor="white")
        axis.set_xlabel(LABELS[name], fontsize=9)
        axis.set_ylabel("Observations")
        axis.grid(axis="y", alpha=0.2)
    _save(figure, path, dpi)


def plot_correlation(matrix: pd.DataFrame, path: Path, dpi: int) -> None:
    """Plot Pearson coefficients on a fixed scale."""
    figure = Figure(figsize=(6, 5), layout="constrained")
    axis = figure.subplots()
    image = axis.imshow(
        np.ma.masked_invalid(matrix.to_numpy(dtype=float)),
        vmin=-1,
        vmax=1,
        cmap="coolwarm",
    )
    names = ["USD/IDR return", "Rate change", "Brent change"]
    axis.set_xticks(range(len(names)), names, rotation=25, ha="right")
    axis.set_yticks(range(len(names)), names)
    axis.set_title("Pearson correlation")
    for row in range(len(names)):
        for column in range(len(names)):
            value = matrix.iloc[row, column]
            axis.text(
                column,
                row,
                f"{value:.2f}" if pd.notna(value) else "N/A",
                ha="center",
                va="center",
            )
    figure.colorbar(image, ax=axis, label="Correlation")
    _save(figure, path, dpi)


def write_eda_figures(
    data: pd.DataFrame, pearson: pd.DataFrame, root: Path, dpi: int
) -> None:
    """Write the standard set of EDA figures."""
    root.mkdir()
    plot_time_series(data, LEVELS, root / "macroeconomic_levels.png", dpi)
    plot_time_series(data, CHANGES, root / "monthly_changes.png", dpi)
    plot_distributions(data, root / "distributions.png", dpi)
    plot_correlation(pearson, root / "correlation_heatmap.png", dpi)
