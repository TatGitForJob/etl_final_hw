from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from local_etl.generators import generate_applications_csv, generate_streaming_jsonl, generate_transactions_csv
from local_etl.transfer import transfer_csv_to_object_storage


ROOT = Path(__file__).resolve().parents[2]


def _run(command: list[str]) -> None:
    subprocess.run(command, cwd=ROOT, check=True)


def generate(args: argparse.Namespace) -> None:
    data_dir = Path(args.data_dir)
    print(generate_transactions_csv(data_dir / "source" / "transactions_v2.csv", args.transactions_mb * 1024 * 1024))
    print(generate_applications_csv(data_dir / "source" / "applications.csv", args.applications_mb * 1024 * 1024))
    print(generate_streaming_jsonl(data_dir / "source" / "loan_events.jsonl", args.streaming_mb * 1024 * 1024))


def transfer(args: argparse.Namespace) -> None:
    result = transfer_csv_to_object_storage(
        Path(args.data_dir) / "source" / "transactions_v2.csv",
        Path(args.data_dir) / "object_storage",
        "transactions_v2",
        "2026-05-01",
    )
    print(result)


def batch(args: argparse.Namespace) -> None:
    _run(
        [
            sys.executable,
            "jobs/batch_applications.py",
            "--input",
            str(Path(args.data_dir) / "source" / "applications.csv"),
            "--output",
            str(Path(args.data_dir) / "mart" / "applications_summary"),
        ]
    )


def stream(args: argparse.Namespace) -> None:
    _run(
        [
            sys.executable,
            "jobs/stream_flatten_loans.py",
            "--input",
            str(Path(args.data_dir) / "source" / "loan_events.jsonl"),
            "--output",
            str(Path(args.data_dir) / "mart" / "loan_events_flat"),
        ]
    )


def all_steps(args: argparse.Namespace) -> None:
    generate(args)
    transfer(args)
    batch(args)
    stream(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run local ETL final homework pipelines.")
    parser.add_argument("--data-dir", default="data", help="Local data root.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate")
    generate_parser.add_argument("--transactions-mb", type=int, default=30)
    generate_parser.add_argument("--applications-mb", type=int, default=50)
    generate_parser.add_argument("--streaming-mb", type=int, default=20)
    generate_parser.set_defaults(func=generate)

    transfer_parser = subparsers.add_parser("transfer")
    transfer_parser.set_defaults(func=transfer)

    batch_parser = subparsers.add_parser("batch")
    batch_parser.set_defaults(func=batch)

    stream_parser = subparsers.add_parser("stream")
    stream_parser.set_defaults(func=stream)

    all_parser = subparsers.add_parser("all")
    all_parser.add_argument("--transactions-mb", type=int, default=30)
    all_parser.add_argument("--applications-mb", type=int, default=50)
    all_parser.add_argument("--streaming-mb", type=int, default=20)
    all_parser.set_defaults(func=all_steps)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
