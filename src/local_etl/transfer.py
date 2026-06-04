from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class TransferResult:
    source_path: Path
    output_path: Path
    rows: int


def transfer_csv_to_object_storage(
    source_path: Path,
    object_storage_root: Path,
    dataset_name: str,
    partition_date: str,
) -> TransferResult:
    frame = pd.read_csv(source_path)
    output_dir = object_storage_root / f"dataset={dataset_name}" / f"dt={partition_date}"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "part-00000.parquet"
    frame.to_parquet(output_path, index=False)
    return TransferResult(source_path=source_path, output_path=output_path, rows=len(frame))
