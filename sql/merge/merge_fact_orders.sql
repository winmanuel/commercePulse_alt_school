MERGE `commercepulse-edu-1.commercepulse_dw.fact_orders` T
USING `commercepulse-edu-1.commercepulse_dw.stg_fact_orders` S
ON T.order_id = S.order_id

WHEN MATCHED AND (
  T.last_ingested_at IS NULL OR S.last_ingested_at >= T.last_ingested_at
) THEN
  UPDATE SET
    vendor = S.vendor,
    customer_id = S.customer_id,
    order_status = S.order_status,
    order_total = S.order_total,
    currency = S.currency,
    created_at = S.created_at,
    updated_at = S.updated_at,
    last_event_time = S.last_event_time,
    last_ingested_at = S.last_ingested_at,
    source_event_id = S.source_event_id

WHEN NOT MATCHED THEN
  INSERT (
    order_id, vendor, customer_id, order_status, order_total, currency,
    created_at, updated_at, last_event_time, last_ingested_at, source_event_id
  )
  VALUES (
    S.order_id, S.vendor, S.customer_id, S.order_status, S.order_total, S.currency,
    S.created_at, S.updated_at, S.last_event_time, S.last_ingested_at, S.source_event_id
  );