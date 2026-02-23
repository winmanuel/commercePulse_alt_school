WITH order_first AS (
  SELECT
    order_id,
    MIN(
      CASE
        WHEN REGEXP_CONTAINS(CAST(last_event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(last_event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(last_event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(last_event_time AS STRING))
        ELSE TIMESTAMP(CAST(last_event_time AS STRING))
      END
    ) AS order_time
  FROM `commercepulse-edu-1.commercepulse_dw.fact_orders`
  WHERE last_event_time IS NOT NULL
  GROUP BY order_id
),
payment_first AS (
  SELECT
    order_id,
    MIN(
      CASE
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(event_time AS STRING))
        ELSE TIMESTAMP(CAST(event_time AS STRING))
      END
    ) AS pay_time
  FROM `commercepulse-edu-1.commercepulse_dw.fact_payments`
  WHERE event_time IS NOT NULL
  GROUP BY order_id
)
SELECT
  AVG(TIMESTAMP_DIFF(pay_time, order_time, MINUTE)) AS avg_minutes_order_to_payment,
  AVG(TIMESTAMP_DIFF(pay_time, order_time, HOUR)) AS avg_hours_order_to_payment
FROM order_first o
JOIN payment_first p USING(order_id)
WHERE pay_time >= order_time
  AND order_time >= TIMESTAMP('2023-01-01');