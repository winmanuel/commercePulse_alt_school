WITH p AS (
  SELECT
    vendor,
    COUNT(*) AS attempts,
    SUM(
      CASE
        WHEN LOWER(COALESCE(payment_status,'')) IN ('success','succeeded','paid','confirmed','completed')
        THEN 1 ELSE 0
      END
    ) AS successes
  FROM `commercepulse-edu-1.commercepulse_dw.fact_payments`
  GROUP BY vendor
)
SELECT
  vendor,
  attempts,
  successes,
  SAFE_DIVIDE(successes, NULLIF(attempts,0)) AS success_rate
FROM p
ORDER BY success_rate ASC, attempts DESC;