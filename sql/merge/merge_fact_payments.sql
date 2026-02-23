MERGE `commercepulse-edu-1.commercepulse_dw.fact_payments` T
USING `commercepulse-edu-1.commercepulse_dw.stg_fact_payments` S
ON T.event_id = S.event_id

WHEN NOT MATCHED THEN
  INSERT (
    event_id,
    event_type,
    order_id,
    vendor,
    payment_status,
    amount,
    currency,
    event_time,
    ingested_at
  )
  VALUES (
    S.event_id,
    S.event_type,
    S.order_id,
    S.vendor,
    S.payment_status,
    S.amount,
    S.currency,
    S.event_time,
    S.ingested_at
  );