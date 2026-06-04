from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError:
    DAG = None
    PythonOperator = None


PROJECT_ROOT = Path(os.environ.get("LOCAL_ETL_PROJECT_ROOT", Path(__file__).resolve().parents[1]))
DATA_DIR = Path(os.environ.get("LOCAL_ETL_DATA_DIR", PROJECT_ROOT / "data"))


def _run_cli(command: str) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT / "src")
    subprocess.run(
        [sys.executable, "-m", "local_etl.cli", "--data-dir", str(DATA_DIR), command],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )


def generate_data() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT / "src")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "local_etl.cli",
            "--data-dir",
            str(DATA_DIR),
            "generate",
            "--transactions-mb",
            os.environ.get("LOCAL_ETL_TRANSACTIONS_MB", "30"),
            "--applications-mb",
            os.environ.get("LOCAL_ETL_APPLICATIONS_MB", "50"),
            "--streaming-mb",
            os.environ.get("LOCAL_ETL_STREAMING_MB", "20"),
        ],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )


if DAG is not None:
    with DAG(
        dag_id="local_etl_final_hw",
        start_date=datetime(2026, 5, 1),
        schedule=None,
        catchup=False,
        tags=["etl", "final_hw", "local"],
    ) as dag:
        generate = PythonOperator(task_id="generate_source_data", python_callable=generate_data)
        transfer = PythonOperator(task_id="transfer_ydb_to_object_storage", python_callable=lambda: _run_cli("transfer"))
        batch = PythonOperator(task_id="run_pyspark_batch", python_callable=lambda: _run_cli("batch"))
        streaming = PythonOperator(task_id="run_pyspark_stream_flatten", python_callable=lambda: _run_cli("stream"))

        generate >> transfer >> batch >> streaming
