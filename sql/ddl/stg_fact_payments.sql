CREATE TABLE IF NOT EXISTS `commercepulse-edu-1.commercepulse_dw.stg_fact_payments` (
  event_id STRING NOT NULL,
  event_type STRING,
  order_id STRING,
  vendor STRING,
  payment_status STRING,
  amount NUMERIC,
  currency STRING,
  event_time STRING,
  ingested_at TIMESTAMP
);