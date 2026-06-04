CREATE OR REPLACE TEMP VIEW applications_summary AS
SELECT
    region_code,
    product_type,
    decision_status,
    COUNT(*) AS applications,
    SUM(requested_amount) AS requested_amount_sum,
    SUM(approved_amount) AS approved_amount_sum,
    ROUND(AVG(processing_time_sec), 2) AS processing_time_avg,
    ROUND(AVG(credit_score), 2) AS credit_score_avg
FROM applications
GROUP BY region_code, product_type, decision_status;
