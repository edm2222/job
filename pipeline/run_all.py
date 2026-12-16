"""Single CLI entrypoint to run the full DE + CH physician job pipeline."""

from __future__ import annotations

import argparse
import datetime
import json

from pipeline.ingest import ingest_all
from pipeline.process_and_export import process_and_export


def main():
    parser = argparse.ArgumentParser(description="Run DE + CH Physician Job Market pipeline")
    parser.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="Run date in YYYY-MM-DD (default: today)",
    )
    args = parser.parse_args()

    print(f"=== DE + CH Physician Job Market Pipeline ({args.date}) ===")
    raw_batches = ingest_all(run_date=args.date)
    meta = process_and_export(raw_batches, run_date=args.date)
    print("\n=== Done ===")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
