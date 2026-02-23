CREATE TABLE IF NOT EXISTS `commercepulse-edu-1.commercepulse_dw.stg_fact_shipments` (
  event_id STRING NOT NULL,
  event_type STRING,
  order_id STRING,
  vendor STRING,
  shipment_id STRING,
  shipment_status STRING,
  carrier STRING,
  tracking_number STRING,
  shipped_at STRING,
  delivered_at STRING,
  event_time STRING,
  ingested_at TIMESTAMP
);