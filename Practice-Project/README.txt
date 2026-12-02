PYTHON CORE — PRACTICAL ORDER PIPELINE

Requirements
- A modern Python 3 installation
- pytest for running the test suite (optional)

Run directly from this directory without installing the package:

  python run_pipeline.py input/orders.csv input/orders.jsonl --output-dir output --verbose

Run the tests:

  python -m pytest

If pytest is not installed in your environment, install it in your virtual
environment with: python -m pip install pytest

Optional: install the project in editable mode to use the order-pipeline command:

  python -m pip install -e ".[test]"
  order-pipeline input/orders.csv input/orders.jsonl --output-dir output --verbose

The application reads CSV and JSON Lines files, validates records, normalizes
selected fields, rejects invalid or duplicate order IDs, and streams accepted
orders to a clean CSV. It writes a JSON summary and a JSON Lines rejection file.

Design notes
- The code uses only the Python standard library at runtime.
- Email and currency checks are deliberately basic shape checks, not full RFC or ISO registry validation.
- Decimal is used for money-like values; binary float is not appropriate here.
- Input is streamed one row at a time, while the ID set is retained in memory for
  duplicate detection. For very large datasets, move this state to a database or
  another persistent deduplication store.
- Invalid record data is written to the rejection file. A malformed JSONL line
  or unsupported file format fails the input file rather than being silently
  skipped; this keeps a corrupt input file visible to the operator.
- Output files are written to temporary files before replacement. Each file
  replacement is atomic on a typical local filesystem; replacing multiple files
  is not a single transaction.
- Rejected rows retain their source and line number so they can be investigated.
