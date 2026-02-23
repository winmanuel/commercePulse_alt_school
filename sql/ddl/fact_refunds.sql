CREATE TABLE IF NOT EXISTS `commercepulse-edu-1.commercepulse_dw.fact_refunds` (
  event_id STRING NOT NULL,
  event_type STRING,
  order_id STRING,
  vendor STRING,
  refund_status STRING,
  refund_amount NUMERIC,
  currency STRING,
  refunded_at STRING,
  is_partial BOOL,
  items_json STRING,
  event_time STRING,
  ingested_at TIMESTAMP
);