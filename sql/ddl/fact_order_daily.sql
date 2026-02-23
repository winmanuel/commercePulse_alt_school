CREATE TABLE IF NOT EXISTS `commercepulse-edu-1.commercepulse_dw.fact_order_daily` (
  date_key DATE,
  gross_revenue NUMERIC,
  refunded_amount NUMERIC,
  net_revenue NUMERIC,
  refund_rate FLOAT64,
  payment_attempts INT64,
  payment_successes INT64,
  payment_success_rate FLOAT64,
  late_refund_events INT64,
  refund_events INT64,
  late_refund_pct FLOAT64
);