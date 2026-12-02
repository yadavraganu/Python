from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Order:
    order_id: str
    customer_email: str
    order_date: date
    amount: Decimal
    currency: str


@dataclass(frozen=True, slots=True)
class PipelineResult:
    input_files: int
    accepted: int
    rejected: int
    duplicate_ids: int
    output_file: Path
    summary_file: Path
    rejected_file: Path
