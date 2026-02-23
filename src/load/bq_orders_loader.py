import os
import subprocess
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient
from google.cloud import bigquery

from src.transform.normalize import normalize_order_event

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION")

GCP_PROJECT_ID = (os.getenv("GCP_PROJECT_ID") or "").strip()
BQ_DATASET = (os.getenv("BQ_DATASET") or "").strip()

BQ_CMD = r"C:\Users\winma\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\bq.cmd"


def extract_order_events() -> List[Dict[str, Any]]:
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]

    cursor = col.find(
        {"event_type": {"$in": ["historical_order", "order_created", "order_updated", "order_corrected"]}},
        {"_id": 0},
    )
    return list(cursor)


def load_df_to_bq_staging(df: pd.DataFrame, table_id: str) -> None:
    tmp_dir = Path("data") / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    csv_path = tmp_dir / "stg_fact_orders.csv"
    df.to_csv(csv_path, index=False)

    cmd = [
        BQ_CMD,
        "load",
        "--replace",
        "--source_format=CSV",
        "--skip_leading_rows=1",
        table_id,
        str(csv_path),
        "order_id:STRING,vendor:STRING,customer_id:STRING,order_status:STRING,order_total:NUMERIC,currency:STRING,created_at:STRING,updated_at:STRING,last_event_time:STRING,last_ingested_at:TIMESTAMP,source_event_id:STRING",
    ]

    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def run_merge(sql_path: str) -> None:
    client = bigquery.Client(project=GCP_PROJECT_ID)
    with open(sql_path, "r", encoding="utf-8") as f:
        query = f.read()
    job = client.query(query)
    job.result()


def main():
    events = extract_order_events()
    print(f"Extracted order events: {len(events)}")

    rows = [normalize_order_event(e) for e in events]
    df = pd.DataFrame(rows)

    # Drop rows missing order_id (can’t be used for snapshot)
    df = df[df["order_id"].notna()].copy()

    # Parse last_ingested_at so we can sort reliably
    df["last_ingested_at"] = pd.to_datetime(df["last_ingested_at"], errors="coerce")

    # Sort so the latest ingestion wins
    df = df.sort_values(["order_id", "last_ingested_at"], ascending=[True, True])

    # Keep the latest row per order_id
    latest_df = df.groupby("order_id", as_index=False).tail(1)

    print(f"Latest order snapshot rows: {len(latest_df)}")

    stg_table = f"{GCP_PROJECT_ID}:{BQ_DATASET}.stg_fact_orders"
    load_df_to_bq_staging(latest_df, stg_table)
    print(f"Loaded staging table: {stg_table} with {len(latest_df)} rows")

    run_merge("sql/merge/merge_fact_orders.sql")
    print("Merge completed into fact_orders")


if __name__ == "__main__":
    main()