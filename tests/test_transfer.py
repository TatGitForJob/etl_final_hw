from pathlib import Path

import pandas as pd

from local_etl.transfer import transfer_csv_to_object_storage


def test_transfer_csv_to_object_storage_writes_partitioned_parquet(tmp_path: Path):
    source = tmp_path / "ydb" / "transactions_v2.csv"
    source.parent.mkdir()
    pd.DataFrame(
        [
            {
                "call_id": "call_1",
                "call_time": "2026-05-01 11:42:15",
                "client_id": "client_4412",
                "region_code": "DE-HE",
                "campaign_type": "credit_card_offer",
                "call_status": "answered",
                "client_response": "interested",
                "duration_sec": 184,
                "follow_up_required": True,
            }
        ]
    ).to_csv(source, index=False)

    result = transfer_csv_to_object_storage(
        source,
        tmp_path / "object_storage",
        dataset_name="transactions_v2",
        partition_date="2026-05-01",
    )

    assert result.rows == 1
    assert result.output_path.exists()
    copied = pd.read_parquet(result.output_path)
    assert copied.loc[0, "call_id"] == "call_1"
    assert "dataset=transactions_v2" in str(result.output_path)
    assert "dt=2026-05-01" in str(result.output_path)
