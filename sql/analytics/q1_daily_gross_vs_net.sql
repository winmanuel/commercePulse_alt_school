SELECT
  date_key,
  gross_revenue,
  refunded_amount,
  net_revenue,
  refund_rate
FROM `commercepulse-edu-1.commercepulse_dw.fact_order_daily`
ORDER BY date_key;