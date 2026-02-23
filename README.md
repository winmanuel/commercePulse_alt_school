# CommercePulse Data Engineering Pipeline

## Project Overview

This project implements a complete end-to-end data pipeline for an event-driven ecommerce system.

The system ingests raw events from MongoDB, normalizes them into structured fact tables, loads them into BigQuery, and builds analytical datasets for business KPIs.

---

## Architecture Summary

Raw Events (MongoDB)
        ↓
Python ETL (Normalization + Idempotent Loading)
        ↓
BigQuery Staging Tables
        ↓
Merge into Fact Tables
        ↓
Aggregated Daily Fact Table
        ↓
Analytics Layer (KPI Queries)

---

## Key KPIs Implemented

- Daily Gross Revenue
- Net Revenue
- Refund Rate
- Vendor Payment Success Rate
- Late Refund Percentage
- Average Time from Order to Payment

---

## Technical Highlights

- Idempotent ingestion
- Schema normalization across heterogeneous event types
- Handling of multiple timestamp formats
- Snapshot logic for order events
- Defensive timestamp parsing
- Late refund detection logic
- Data warehouse dimensional modeling

---

## Timestamp Challenges Solved

Three different timestamp formats were detected in raw data:

1. Unix seconds
2. ISO timestamps
3. Slash-formatted timestamps (YYYY/MM/DD HH:MM:SS)

A robust parsing strategy using REGEXP and conditional TIMESTAMP conversion was implemented to standardize time fields.

---

## How to Run

See RUNBOOK.md for full execution steps.