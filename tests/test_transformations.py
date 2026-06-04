from local_etl.transformations import flatten_loan_event, summarize_applications


def test_flatten_loan_event_extracts_nested_fields_and_document_statuses():
    event = {
        "application_id": "loan_784512",
        "customer": {"customer_id": "cust_441", "region": "DE-HE"},
        "loan": {"amount": 15000, "term_months": 36},
        "scoring": {"score": 712, "risk_level": "medium"},
        "documents": [{"type": "passport", "status": "verified"}],
        "decision_status": "manual_review",
        "submitted_at": "2026-05-01T10:15:11Z",
    }

    flat = flatten_loan_event(event)

    assert flat == {
        "application_id": "loan_784512",
        "customer_id": "cust_441",
        "region_code": "DE-HE",
        "amount": 15000,
        "term_months": 36,
        "score": 712,
        "risk_level": "medium",
        "documents": "passport:verified",
        "decision_status": "manual_review",
        "submitted_at": "2026-05-01T10:15:11Z",
    }


def test_summarize_applications_groups_by_region_product_and_status():
    records = [
        {
            "region_code": "DE-HE",
            "product_type": "cash_loan",
            "decision_status": "approved",
            "requested_amount": 12000,
            "approved_amount": 12000,
            "processing_time_sec": 12,
        },
        {
            "region_code": "DE-HE",
            "product_type": "cash_loan",
            "decision_status": "rejected",
            "requested_amount": 8000,
            "approved_amount": 0,
            "processing_time_sec": 20,
        },
    ]

    summary = summarize_applications(records)

    assert summary == [
        {
            "region_code": "DE-HE",
            "product_type": "cash_loan",
            "decision_status": "approved",
            "applications": 1,
            "requested_amount_sum": 12000,
            "approved_amount_sum": 12000,
            "processing_time_avg": 12.0,
        },
        {
            "region_code": "DE-HE",
            "product_type": "cash_loan",
            "decision_status": "rejected",
            "applications": 1,
            "requested_amount_sum": 8000,
            "approved_amount_sum": 0,
            "processing_time_avg": 20.0,
        },
    ]
