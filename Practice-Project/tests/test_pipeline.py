import csv
import json
from pathlib import Path

from order_pipeline.pipeline import run_pipeline


def test_pipeline_accepts_valid_rows_and_rejects_duplicates(tmp_path: Path):
    source = tmp_path / "orders.csv"
    source.write_text(
        "order_id,customer_email,order_date,amount,currency\n"
        "A-1,BUYER@example.com,2026-11-20,10.50,usd\n"
        "A-1,other@example.com,2026-11-21,7.00,USD\n"
        "A-2,not-an-email,2026-11-22,5.00,INR\n",
        encoding="utf-8",
    )

    result = run_pipeline([source], tmp_path / "out")

    assert result.accepted == 1
    assert result.rejected == 2
    assert result.duplicate_ids == 1

    with result.output_file.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["customer_email"] == "buyer@example.com"
    assert rows[0]["amount"] == "10.50"

    summary = json.loads(result.summary_file.read_text(encoding="utf-8"))
    assert summary["by_currency"]["USD"]["total"] == "10.50"


def test_pipeline_reads_jsonl_and_deduplicates_across_files(tmp_path: Path):
    csv_input = tmp_path / "first.csv"
    jsonl_input = tmp_path / "second.jsonl"
    csv_input.write_text(
        "order_id,customer_email,order_date,amount,currency\n"
        "A-1,a@example.com,2026-11-20,10,USD\n",
        encoding="utf-8",
    )
    jsonl_input.write_text(
        '{"order_id":"A-1","customer_email":"b@example.com",'
        '"order_date":"2026-11-21","amount":"7","currency":"USD"}\n'
        '{"order_id":"A-2","customer_email":"c@example.com",'
        '"order_date":"2026-11-22","amount":"5","currency":"INR"}\n',
        encoding="utf-8",
    )

    result = run_pipeline([csv_input, jsonl_input], tmp_path / "out")

    assert result.accepted == 2
    assert result.rejected == 1
    assert result.duplicate_ids == 1
