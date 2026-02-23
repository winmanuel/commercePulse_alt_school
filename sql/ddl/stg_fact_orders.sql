CREATE TABLE IF NOT EXISTS `commercepulse-edu-1.commercepulse_dw.stg_fact_orders` (
  order_id STRING NOT NULL,
  vendor STRING,
  customer_id STRING,
  order_status STRING,
  order_total NUMERIC,
  currency STRING,
  created_at STRING,
  updated_at STRING,
  last_event_time STRING,
  last_ingested_at TIMESTAMP,
  source_event_id STRING
);