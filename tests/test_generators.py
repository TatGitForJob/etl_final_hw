from pathlib import Path

import pandas as pd

from local_etl.generators import generate_applications_csv, generate_streaming_jsonl, generate_transactions_csv


def test_generate_transactions_csv_has_expected_schema_and_min_size(tmp_path: Path):
    target = tmp_path / "transactions_v2.csv"

    metadata = generate_transactions_csv(target, min_bytes=64 * 1024, seed=7)

    assert metadata.rows > 0
    assert metadata.bytes_written >= 64 * 1024
    frame = pd.read_csv(target, nrows=5)
    assert list(frame.columns) == [
        "call_id",
        "call_time",
        "client_id",
        "region_code",
        "campaign_type",
        "call_status",
        "client_response",
        "duration_sec",
        "follow_up_required",
    ]


def test_generate_applications_csv_has_expected_schema_and_min_size(tmp_path: Path):
    target = tmp_path / "applications.csv"

    metadata = generate_applications_csv(target, min_bytes=64 * 1024, seed=11)

    assert metadata.rows > 0
    assert metadata.bytes_written >= 64 * 1024
    frame = pd.read_csv(target, nrows=5)
    assert list(frame.columns) == [
        "application_id",
        "event_time",
        "customer_id",
        "region_code",
        "product_type",
        "requested_amount",
        "term_months",
        "credit_score",
        "risk_level",
        "decision_status",
        "approved_amount",
        "channel",
        "employee_review_flag",
        "processing_time_sec",
    ]


def test_generate_streaming_jsonl_contains_nested_records(tmp_path: Path):
    target = tmp_path / "loan_events.jsonl"

    metadata = generate_streaming_jsonl(target, min_bytes=32 * 1024, seed=13)

    assert metadata.rows > 0
    assert metadata.bytes_written >= 32 * 1024
    first_line = target.read_text(encoding="utf-8").splitlines()[0]
    assert '"customer"' in first_line
    assert '"loan"' in first_line
    assert '"documents"' in first_line
