# Tradeoffs and Assumptions

## Assumptions

- event_time represents the true business timestamp.
- last_event_time approximates order creation.
- vendor field exists in payment events.

---

## Tradeoffs

### 1. CLI-based BigQuery loading
Pros:
- Simple
- Transparent
- Easy to debug

Cons:
- Not production-grade
- No orchestration layer

---

### 2. Timestamp Parsing in SQL
Pros:
- Centralized logic
- Flexible handling

Cons:
- Repeated CASE statements
- Could be abstracted into UDF

---

### 3. No Airflow / Orchestration
This project focuses on core pipeline logic rather than orchestration.

---

### 4. Snapshot Order Modeling
Latest snapshot chosen rather than full SCD Type 2 history.