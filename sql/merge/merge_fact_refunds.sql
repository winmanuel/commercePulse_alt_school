MERGE `commercepulse-edu-1.commercepulse_dw.fact_refunds` T
USING `commercepulse-edu-1.commercepulse_dw.stg_fact_refunds` S
ON T.event_id = S.event_id
WHEN NOT MATCHED THEN
  INSERT (
    event_id, event_type, order_id, vendor, refund_status, refund_amount, currency,
    refunded_at, is_partial, items_json, event_time, ingested_at
  )
  VALUES (
    S.event_id, S.event_type, S.order_id, S.vendor, S.refund_status, S.refund_amount, S.currency,
    S.refunded_at, S.is_partial, S.items_json, S.event_time, S.ingested_at
  );