CREATE OR REPLACE TABLE `commercepulse-edu-1.commercepulse_dw.fact_order_daily` AS
WITH
-- Parse event_time safely into a TIMESTAMP
-- Supports:
--  - unix seconds (digits only)
--  - ISO timestamps
--  - "YYYY/MM/DD HH:MM:SS" (slash format)
payments AS (
  SELECT
    DATE(
      CASE
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(event_time AS STRING))
        ELSE TIMESTAMP(CAST(event_time AS STRING))
      END
    ) AS date_key,
    COUNT(*) AS payment_attempts,
    SUM(
      CASE
        WHEN LOWER(COALESCE(payment_status, '')) IN ('success','succeeded','paid','confirmed','completed')
        THEN 1 ELSE 0
      END
    ) AS payment_successes,
    SUM(
      CASE
        WHEN LOWER(COALESCE(payment_status, '')) IN ('success','succeeded','paid','confirmed','completed')
        THEN COALESCE(amount, 0)
        ELSE 0
      END
    ) AS gross_revenue
  FROM `commercepulse-edu-1.commercepulse_dw.fact_payments`
  WHERE event_time IS NOT NULL
  GROUP BY date_key
),

refunds AS (
  SELECT
    DATE(
      CASE
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(event_time AS STRING))
        ELSE TIMESTAMP(CAST(event_time AS STRING))
      END
    ) AS date_key,
    COUNT(*) AS refund_events,
    SUM(COALESCE(refund_amount, 0)) AS refunded_amount
  FROM `commercepulse-edu-1.commercepulse_dw.fact_refunds`
  WHERE event_time IS NOT NULL
  GROUP BY date_key
),

late_refunds AS (
  SELECT
    DATE(
      CASE
        WHEN REGEXP_CONTAINS(CAST(r.event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(r.event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(r.event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(r.event_time AS STRING))
        ELSE TIMESTAMP(CAST(r.event_time AS STRING))
      END
    ) AS date_key,
    COUNT(*) AS late_refund_events
  FROM `commercepulse-edu-1.commercepulse_dw.fact_refunds` r
  JOIN `commercepulse-edu-1.commercepulse_dw.fact_payments` p
    ON r.order_id = p.order_id
  WHERE r.event_time IS NOT NULL
    AND p.event_time IS NOT NULL
    AND DATE(
      CASE
        WHEN REGEXP_CONTAINS(CAST(r.event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(r.event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(r.event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(r.event_time AS STRING))
        ELSE TIMESTAMP(CAST(r.event_time AS STRING))
      END
    ) >
    DATE(
      CASE
        WHEN REGEXP_CONTAINS(CAST(p.event_time AS STRING), r'^[0-9]+$')
          THEN TIMESTAMP_SECONDS(CAST(p.event_time AS INT64))
        WHEN REGEXP_CONTAINS(CAST(p.event_time AS STRING), r'^\d{4}/\d{2}/\d{2} ')
          THEN PARSE_TIMESTAMP('%Y/%m/%d %H:%M:%S', CAST(p.event_time AS STRING))
        ELSE TIMESTAMP(CAST(p.event_time AS STRING))
      END
    ) + 1
  GROUP BY date_key
)

SELECT
  d.date_key,
  COALESCE(p.gross_revenue, 0) AS gross_revenue,
  COALESCE(r.refunded_amount, 0) AS refunded_amount,
  COALESCE(p.gross_revenue, 0) - COALESCE(r.refunded_amount, 0) AS net_revenue,

  SAFE_DIVIDE(COALESCE(r.refunded_amount, 0), NULLIF(COALESCE(p.gross_revenue, 0), 0)) AS refund_rate,

  COALESCE(p.payment_attempts, 0) AS payment_attempts,
  COALESCE(p.payment_successes, 0) AS payment_successes,
  SAFE_DIVIDE(COALESCE(p.payment_successes, 0), NULLIF(COALESCE(p.payment_attempts, 0), 0)) AS payment_success_rate,

  COALESCE(l.late_refund_events, 0) AS late_refund_events,
  COALESCE(r.refund_events, 0) AS refund_events,
  SAFE_DIVIDE(COALESCE(l.late_refund_events, 0), NULLIF(COALESCE(r.refund_events, 0), 0)) AS late_refund_pct

FROM `commercepulse-edu-1.commercepulse_dw.dim_date` d
LEFT JOIN payments p ON d.date_key = p.date_key
LEFT JOIN refunds r ON d.date_key = r.date_key
LEFT JOIN late_refunds l ON d.date_key = l.date_key

WHERE d.date_key BETWEEN '2023-01-01' AND '2023-12-31'
ORDER BY d.date_key;