SELECT
  SUM(late_refund_events) AS late_refund_events,
  SUM(refund_events) AS total_refund_events,
  SAFE_DIVIDE(SUM(late_refund_events), NULLIF(SUM(refund_events),0)) AS late_refund_pct
FROM `commercepulse-edu-1.commercepulse_dw.fact_order_daily`;