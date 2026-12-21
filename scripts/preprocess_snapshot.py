"""Create a processed monthly dataset from a retained FRED snapshot."""

import argparse
from pathlib import Path

from rupiah_research.data.preprocessing import preprocess_snapshot


def main() -> None:
    """Run preprocessing for an explicitly selected snapshot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "snapshot", type=Path, help="Path to the raw snapshot directory"
    )
    parser.add_argument(
        "--output-root", type=Path, help="Processed run parent directory"
    )
    args = parser.parse_args()
    print(f"Processed run: {preprocess_snapshot(args.snapshot, args.output_root)}")


if __name__ == "__main__":
    main()
