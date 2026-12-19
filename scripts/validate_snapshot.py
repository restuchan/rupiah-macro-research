"""Validate the latest stored FRED research snapshot."""

from rupiah_research.data.snapshot_validation import (
    validate_snapshot,
)
from rupiah_research.utils.config import get_project_root


def main() -> None:
    """Validate the most recently created snapshot."""
    snapshot_root = get_project_root() / "data" / "raw" / "fred" / "snapshots"

    snapshots = [path for path in snapshot_root.iterdir() if path.is_dir()]

    if not snapshots:
        raise RuntimeError("No FRED snapshots were found.")

    latest_snapshot = max(
        snapshots,
        key=lambda path: path.name,
    )

    result = validate_snapshot(latest_snapshot)

    print("=" * 60)
    print("SNAPSHOT INTEGRITY VALIDATION")
    print("=" * 60)
    print(f"Snapshot ID: {result['snapshot_id']}")

    for name, details in result["datasets"].items():
        print(f"\nDataset: {name}")
        print(f"Series ID: {details['series_id']}")
        print(f"Observations: {details['observations']}")
        print(f"Start date: {details['start_date']}")
        print(f"End date: {details['end_date']}")

    print("\nValidation status:", result["status"])


if __name__ == "__main__":
    main()
