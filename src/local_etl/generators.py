from __future__ import annotations

import csv
import json
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path


@dataclass(frozen=True)
class GeneratedFile:
    path: Path
    rows: int
    bytes_written: int


REGIONS = ["DE-HE", "DE-BE", "DE-BY", "DE-NW", "DE-HH", "DE-SN"]
CAMPAIGNS = ["credit_card_offer", "cashback", "mortgage_refi", "cash_loan", "deposit"]
CALL_STATUSES = ["answered", "missed", "busy", "voicemail"]
RESPONSES = ["interested", "not_interested", "callback", "no_response"]
PRODUCTS = ["cash_loan", "credit_card", "mortgage", "car_loan", "installment"]
RISK_LEVELS = ["low", "medium", "high"]
DECISIONS = ["approved", "rejected", "manual_review"]
CHANNELS = ["mobile", "web", "office", "call_center", "partner"]
DOCUMENT_TYPES = ["passport", "income_statement", "employment_contract", "bank_statement"]


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _finish(path: Path, rows: int) -> GeneratedFile:
    return GeneratedFile(path=path, rows=rows, bytes_written=path.stat().st_size)


def generate_transactions_csv(path: Path, min_bytes: int = 30 * 1024 * 1024, seed: int = 2026) -> GeneratedFile:
    rng = random.Random(seed)
    _ensure_parent(path)
    start = datetime(2026, 5, 1, 8, 0, 0)
    rows = 0
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "call_id",
                "call_time",
                "client_id",
                "region_code",
                "campaign_type",
                "call_status",
                "client_response",
                "duration_sec",
                "follow_up_required",
            ],
        )
        writer.writeheader()
        while path.stat().st_size < min_bytes:
            rows += 1
            call_time = start + timedelta(seconds=rng.randint(0, 31 * 24 * 3600))
            response = rng.choice(RESPONSES)
            writer.writerow(
                {
                    "call_id": f"call_202605_{rows:08d}",
                    "call_time": call_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "client_id": f"client_{rng.randint(1000, 999999)}",
                    "region_code": rng.choice(REGIONS),
                    "campaign_type": rng.choice(CAMPAIGNS),
                    "call_status": rng.choice(CALL_STATUSES),
                    "client_response": response,
                    "duration_sec": rng.randint(5, 720),
                    "follow_up_required": response in {"interested", "callback"},
                }
            )
    return _finish(path, rows)


def generate_applications_csv(path: Path, min_bytes: int = 50 * 1024 * 1024, seed: int = 2027) -> GeneratedFile:
    rng = random.Random(seed)
    _ensure_parent(path)
    start = datetime(2026, 5, 1, 0, 0, 0)
    rows = 0
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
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
            ],
        )
        writer.writeheader()
        while path.stat().st_size < min_bytes:
            rows += 1
            requested = rng.randrange(1_000, 80_000, 500)
            score = rng.randint(420, 850)
            risk = "low" if score >= 700 else "medium" if score >= 600 else "high"
            decision = "approved" if score >= 680 else "manual_review" if score >= 580 else "rejected"
            approved = requested if decision == "approved" else 0
            event_time = start + timedelta(seconds=rng.randint(0, 31 * 24 * 3600))
            writer.writerow(
                {
                    "application_id": f"app_202605_{rows:08d}",
                    "event_time": event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "customer_id": f"cust_{rng.randint(10000, 999999)}",
                    "region_code": rng.choice(REGIONS),
                    "product_type": rng.choice(PRODUCTS),
                    "requested_amount": requested,
                    "term_months": rng.choice([6, 12, 18, 24, 36, 48, 60]),
                    "credit_score": score,
                    "risk_level": risk,
                    "decision_status": decision,
                    "approved_amount": approved,
                    "channel": rng.choice(CHANNELS),
                    "employee_review_flag": decision == "manual_review",
                    "processing_time_sec": rng.randint(3, 180),
                }
            )
    return _finish(path, rows)


def generate_streaming_jsonl(path: Path, min_bytes: int = 20 * 1024 * 1024, seed: int = 2028) -> GeneratedFile:
    rng = random.Random(seed)
    _ensure_parent(path)
    start = datetime(2026, 5, 1, 0, 0, 0)
    rows = 0
    with path.open("w", encoding="utf-8") as handle:
        while path.stat().st_size < min_bytes:
            rows += 1
            score = rng.randint(420, 850)
            risk = "low" if score >= 700 else "medium" if score >= 600 else "high"
            decision = "approved" if score >= 700 else "manual_review" if score >= 580 else "rejected"
            submitted_at = start + timedelta(seconds=rng.randint(0, 31 * 24 * 3600))
            docs = [
                {"type": doc_type, "status": rng.choice(["verified", "pending", "rejected"])}
                for doc_type in rng.sample(DOCUMENT_TYPES, rng.randint(1, 3))
            ]
            event = {
                "application_id": f"loan_{rows:08d}",
                "customer": {"customer_id": f"cust_{rng.randint(10000, 999999)}", "region": rng.choice(REGIONS)},
                "loan": {"amount": rng.randrange(1_000, 80_000, 500), "term_months": rng.choice([6, 12, 24, 36, 60])},
                "scoring": {"score": score, "risk_level": risk},
                "documents": docs,
                "decision_status": decision,
                "submitted_at": submitted_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            handle.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")
    return _finish(path, rows)
