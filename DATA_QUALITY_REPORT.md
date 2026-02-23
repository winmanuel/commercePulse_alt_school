# Data Quality Report

## 1. Timestamp Inconsistencies

Detected timestamp formats:
- Unix seconds
- ISO format
- Slash format
- Epoch default (1970-01-01)

Mitigation:
- Conditional parsing logic
- REGEXP-based detection
- Filtering unrealistic timestamps (e.g., < 2023-01-01)

---

## 2. Late Refund Behavior

Findings:
- 103 late refunds out of 216 total refunds
- ~47.7% late refund rate

Implication:
Operational process may allow significant delayed refunds.

---

## 3. Order Snapshot Logic

Issue:
Orders appeared multiple times as event snapshots.

Solution:
- Extract latest order snapshot per order_id
- Use MIN/MAX logic to ensure stable snapshot

---

## 4. Payment Success Rate

Vendor: unknown_vendor
Success rate: 75%

Indicates:
1 in 4 payment attempts fail.

---

## 5. Time-to-Payment Metric

Initial metric skewed by epoch timestamps.
Corrected by filtering unrealistic order_time values.

Average time to payment: ~115 days (business semantics require validation).