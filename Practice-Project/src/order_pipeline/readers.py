import csv
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class InputFormatError(ValueError):
    """Raised when an input file cannot be read using a supported format."""


def read_records(path: Path) -> Iterator[tuple[int, dict[str, Any]]]:
    """Yield (source_line, record) pairs from CSV or JSON Lines files."""
    suffix = path.suffix.lower()

    if suffix == ".csv":
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise InputFormatError(f"CSV file has no header: {path}")
            for line_number, row in enumerate(reader, start=2):
                yield line_number, dict(row)
        return

    if suffix in {".jsonl", ".ndjson"}:
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    value = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise InputFormatError(
                        f"Invalid JSON on line {line_number} in {path}: {exc.msg}"
                    ) from exc
                if not isinstance(value, dict):
                    raise InputFormatError(
                        f"Expected a JSON object on line {line_number} in {path}"
                    )
                yield line_number, value
        return

    raise InputFormatError(
        f"Unsupported input format for {path}; use .csv, .jsonl, or .ndjson"
    )
