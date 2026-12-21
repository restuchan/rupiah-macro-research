"""Generate an exploratory analysis from a retained processed run."""

import argparse
from pathlib import Path

from rupiah_research.analysis.eda_pipeline import run_eda


def main() -> None:
    """Run EDA for an explicitly selected Step 18 output."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "processed_run", type=Path, help="Step 18 processed run directory"
    )
    parser.add_argument(
        "--output-root", type=Path, help="Research run parent directory"
    )
    args = parser.parse_args()
    print(f"EDA run: {run_eda(args.processed_run, args.output_root)}")


if __name__ == "__main__":
    main()
