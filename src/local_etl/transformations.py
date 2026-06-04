from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable


def flatten_loan_event(event: dict[str, Any]) -> dict[str, Any]:
    documents = event.get("documents") or []
    return {
        "application_id": event.get("application_id"),
        "customer_id": (event.get("customer") or {}).get("customer_id"),
        "region_code": (event.get("customer") or {}).get("region"),
        "amount": (event.get("loan") or {}).get("amount"),
        "term_months": (event.get("loan") or {}).get("term_months"),
        "score": (event.get("scoring") or {}).get("score"),
        "risk_level": (event.get("scoring") or {}).get("risk_level"),
        "documents": ",".join(f"{doc.get('type')}:{doc.get('status')}" for doc in documents),
        "decision_status": event.get("decision_status"),
        "submitted_at": event.get("submitted_at"),
    }


def summarize_applications(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str], dict[str, Any]] = defaultdict(
        lambda: {
            "applications": 0,
            "requested_amount_sum": 0,
            "approved_amount_sum": 0,
            "processing_time_total": 0,
        }
    )
    for record in records:
        key = (record["region_code"], record["product_type"], record["decision_status"])
        bucket = grouped[key]
        bucket["applications"] += 1
        bucket["requested_amount_sum"] += int(record["requested_amount"])
        bucket["approved_amount_sum"] += int(record["approved_amount"])
        bucket["processing_time_total"] += int(record["processing_time_sec"])

    result = []
    for key in sorted(grouped):
        region_code, product_type, decision_status = key
        bucket = grouped[key]
        result.append(
            {
                "region_code": region_code,
                "product_type": product_type,
                "decision_status": decision_status,
                "applications": bucket["applications"],
                "requested_amount_sum": bucket["requested_amount_sum"],
                "approved_amount_sum": bucket["approved_amount_sum"],
                "processing_time_avg": bucket["processing_time_total"] / bucket["applications"],
            }
        )
    return result
