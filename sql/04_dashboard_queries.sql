-- Query 1: approval funnel by product.
SELECT
    product_type,
    decision_status,
    SUM(applications) AS applications
FROM applications_summary
GROUP BY product_type, decision_status
ORDER BY product_type, decision_status;

-- Query 2: regional approved amount.
SELECT
    region_code,
    SUM(approved_amount_sum) AS approved_amount_sum
FROM applications_summary
GROUP BY region_code
ORDER BY approved_amount_sum DESC;

-- Query 3: streaming risk distribution.
SELECT
    region_code,
    risk_level,
    COUNT(*) AS events
FROM loan_events_flat
GROUP BY region_code, risk_level
ORDER BY region_code, risk_level;
