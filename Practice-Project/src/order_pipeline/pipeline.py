import csv
import json
import logging
import os
import tempfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Iterable

from .models import PipelineResult
from .readers import read_records
from .validation import ValidationError, parse_order

logger = logging.getLogger(__name__)

OUTPUT_FIELDS = ("order_id", "customer_email", "order_date", "amount", "currency")


def _temporary_path(directory: Path, prefix: str) -> Path:
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=directory,
        prefix=f".{prefix}.", suffix=".tmp", delete=False
    )
    path = Path(handle.name)
    handle.close()
    return path


def run_pipeline(input_files: Iterable[Path], output_dir: Path) -> PipelineResult:
    """Stream input records, validate them, de-duplicate IDs and write outputs."""
    paths = [Path(item) for item in input_files]
    if not paths:
        raise ValueError("Provide at least one input file")
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)

    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "orders_clean.csv"
    summary_file = output_dir / "summary.json"
    rejected_file = output_dir / "rejected.jsonl"

    temp_output = _temporary_path(output_dir, "orders_clean")
    temp_summary = _temporary_path(output_dir, "summary")
    temp_rejected = _temporary_path(output_dir, "rejected")

    seen_ids: set[str] = set()
    currency_totals: defaultdict[str, Decimal] = defaultdict(Decimal)
    currency_counts: Counter[str] = Counter()
    accepted = rejected = duplicates = 0

    try:
        with (
            temp_output.open("w", encoding="utf-8", newline="") as clean_handle,
            temp_rejected.open("w", encoding="utf-8") as rejected_handle,
        ):
            writer = csv.DictWriter(clean_handle, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()

            for path in paths:
                for line_number, raw in read_records(path):
                    try:
                        order = parse_order(raw)
                        if order.order_id in seen_ids:
                            duplicates += 1
                            raise ValidationError(
                                f"duplicate order_id: {order.order_id}"
                            )
                        seen_ids.add(order.order_id)
                    except ValidationError as exc:
                        rejected += 1
                        rejection = {
                            "source": str(path),
                            "line": line_number,
                            "reason": str(exc),
                            "record": raw,
                        }
                        rejected_handle.write(json.dumps(rejection, default=str) + "\n")
                        logger.warning(
                            "Rejected record source=%s line=%s reason=%s",
                            path, line_number, exc,
                        )
                        continue

                    writer.writerow({
                        "order_id": order.order_id,
                        "customer_email": order.customer_email,
                        "order_date": order.order_date.isoformat(),
                        "amount": format(order.amount, "f"),
                        "currency": order.currency,
                    })
                    accepted += 1
                    currency_totals[order.currency] += order.amount
                    currency_counts[order.currency] += 1

        summary = {
            "input_files": len(paths),
            "accepted": accepted,
            "rejected": rejected,
            "duplicate_ids": duplicates,
            "by_currency": {
                code: {
                    "count": currency_counts[code],
                    "total": format(total, "f"),
                }
                for code, total in sorted(currency_totals.items())
            },
        }
        with temp_summary.open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2)
            handle.write("\n")

        # Each completed file replaces its previous version atomically.
        os.replace(temp_output, output_file)
        os.replace(temp_rejected, rejected_file)
        os.replace(temp_summary, summary_file)
    except Exception:
        for temporary in (temp_output, temp_summary, temp_rejected):
            temporary.unlink(missing_ok=True)
        raise

    logger.info(
        "Pipeline completed: accepted=%s rejected=%s duplicate_ids=%s",
        accepted, rejected, duplicates,
    )
    return PipelineResult(
        input_files=len(paths), accepted=accepted, rejected=rejected,
        duplicate_ids=duplicates, output_file=output_file,
        summary_file=summary_file, rejected_file=rejected_file,
    )
