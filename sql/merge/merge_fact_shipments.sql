MERGE `commercepulse-edu-1.commercepulse_dw.fact_shipments` T
USING `commercepulse-edu-1.commercepulse_dw.stg_fact_shipments` S
ON T.event_id = S.event_id
WHEN NOT MATCHED THEN
  INSERT (
    event_id, event_type, order_id, vendor, shipment_id, shipment_status, carrier,
    tracking_number, shipped_at, delivered_at, event_time, ingested_at
  )
  VALUES (
    S.event_id, S.event_type, S.order_id, S.vendor, S.shipment_id, S.shipment_status, S.carrier,
    S.tracking_number, S.shipped_at, S.delivered_at, S.event_time, S.ingested_at
  );