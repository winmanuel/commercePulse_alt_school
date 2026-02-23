# System Architecture

## Data Sources

MongoDB event stream:
- historical_order
- payment
- refund
- shipment

Events are stored in a raw collection: events_raw.

---

## ETL Flow

### 1. Ingestion
- Bootstrap loader loads historical data.
- Live loader supports idempotent re-runs.
- Mongo indexes created for event_id.

### 2. Normalization
Each event type is normalized into structured tabular format:

- fact_payments
- fact_refunds
- fact_shipments
- fact_orders (snapshot logic)

### 3. BigQuery Loading
- CSV staging files generated
- Loaded using BigQuery CLI
- Merged into fact tables using SQL MERGE statements

### 4. Aggregation Layer

fact_order_daily is built using:
- Payments
- Refunds
- Late refund detection
- dim_date

---

## Warehouse Design

Star-schema inspired structure:

Fact tables:
- fact_orders
- fact_payments
- fact_refunds
- fact_shipments
- fact_order_daily

Dimension:
- dim_date

---

## Idempotency Strategy

- Staging tables replaced on each run
- MERGE statements ensure no duplicate inserts
- Safe re-runs supported

---

## Data Integrity Controls

- SAFE_DIVIDE used to avoid divide-by-zero
- Timestamp validation logic
- Epoch filtering for corrupted historical records