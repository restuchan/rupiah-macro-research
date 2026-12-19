"""Acquire and store a historical FRED research snapshot."""

from rupiah_research.data.pipeline import (
    acquire_and_store_fred_snapshot,
)


def main() -> None:
    """Run the FRED acquisition and storage workflow."""
    snapshot_path = acquire_and_store_fred_snapshot()

    print("=" * 60)
    print("FRED SNAPSHOT CREATED")
    print("=" * 60)
    print(f"Snapshot location: {snapshot_path}")
    print("Datasets: USD/IDR, Federal Funds Rate, Brent Crude Oil")
    print("Storage format: CSV")
    print("Metadata: metadata.json")


if __name__ == "__main__":
    main()
