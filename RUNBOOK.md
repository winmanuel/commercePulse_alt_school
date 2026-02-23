# Pipeline Runbook

## 1. Activate Environment

venv\Scripts\activate

---

## 2. Ingest Data

python -m src.ingest.bootstrap_loader
python -m src.ingest.live_loader

---

## 3. Normalize

python -m src.transform.normalize

---

## 4. Load to BigQuery

python -m src.load.bq_payments_loader
python -m src.load.bq_refunds_loader
python -m src.load.bq_shipments_loader
python -m src.load.bq_orders_loader

---

## 5. Build Aggregations

bq query --use_legacy_sql=false < sql\agg\build_fact_order_daily.sql

---

## 6. Run Analytics

bq query --use_legacy_sql=false < sql\analytics\q1_daily_gross_vs_net.sql
bq query --use_legacy_sql=false < sql\analytics\q2_payment_success_by_vendor.sql
bq query --use_legacy_sql=false < sql\analytics\q3_avg_time_order_to_payment.sql
bq query --use_legacy_sql=false < sql\analytics\q4_late_refunds_pct.sql