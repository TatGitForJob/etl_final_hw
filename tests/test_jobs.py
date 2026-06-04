from pathlib import Path
import subprocess
import sys

import pandas as pd


def test_batch_applications_job_writes_summary_parquet(tmp_path: Path):
    source = tmp_path / "applications.csv"
    output = tmp_path / "summary"
    pd.DataFrame(
        [
            {
                "application_id": "app_1",
                "event_time": "2026-05-01 09:14:22",
                "customer_id": "cust_1",
                "region_code": "DE-HE",
                "product_type": "cash_loan",
                "requested_amount": 12000,
                "term_months": 24,
                "credit_score": 734,
                "risk_level": "low",
                "decision_status": "approved",
                "approved_amount": 12000,
                "channel": "mobile",
                "employee_review_flag": False,
                "processing_time_sec": 12,
            }
        ]
    ).to_csv(source, index=False)

    subprocess.run(
        [sys.executable, "jobs/batch_applications.py", "--input", str(source), "--output", str(output)],
        check=True,
    )

    frame = pd.read_parquet(output)
    assert frame.loc[0, "region_code"] == "DE-HE"
    assert frame.loc[0, "applications"] == 1
    assert frame.loc[0, "approved_amount_sum"] == 12000


def test_stream_flatten_loans_job_writes_flat_parquet(tmp_path: Path):
    source = tmp_path / "loan_events.jsonl"
    output = tmp_path / "flat"
    source.write_text(
        """
{"application_id":"loan_1","customer":{"customer_id":"cust_1","region":"DE-HE"},"loan":{"amount":15000,"term_months":36},"scoring":{"score":712,"risk_level":"medium"},"documents":[{"type":"passport","status":"verified"}],"decision_status":"manual_review","submitted_at":"2026-05-01T10:15:11Z"}
""".strip()
        + "\n",
        encoding="utf-8",
    )

    subprocess.run(
        [sys.executable, "jobs/stream_flatten_loans.py", "--input", str(source), "--output", str(output)],
        check=True,
    )

    frame = pd.read_parquet(output)
    assert frame.loc[0, "application_id"] == "loan_1"
    assert frame.loc[0, "customer_id"] == "cust_1"
    assert frame.loc[0, "documents"] == "passport:verified"
