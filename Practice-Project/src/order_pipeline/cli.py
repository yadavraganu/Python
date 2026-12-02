import argparse
import logging
from pathlib import Path

from .pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate and normalize CSV or JSONL order files."
    )
    parser.add_argument("inputs", nargs="+", type=Path, help="CSV or JSONL input files")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    result = run_pipeline(args.inputs, args.output_dir)
    print(
        f"Accepted {result.accepted}; rejected {result.rejected}; "
        f"duplicate IDs {result.duplicate_ids}."
    )
    print(f"Clean data: {result.output_file}")
    print(f"Summary: {result.summary_file}")
    print(f"Rejected: {result.rejected_file}")


if __name__ == "__main__":
    main()
