import os
from datetime import datetime, timezone
from typing import List, Dict, Any
import subprocess
from pathlib import Path


import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient
from google.cloud import bigquery

from src.transform.normalize import normalize_payment_event

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION")

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
BQ_DATASET = os.getenv("BQ_DATASET")


def utc_now_iso():
    return datetime.now(timezone.utc).isoformat()


def extract_payment_events() -> List[Dict[str, Any]]:
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]

    # historical + live payment types
    cursor = col.find(
        {"event_type": {"$in": ["historical_payment", "payment_attempt", "payment_confirmed", "payment_failed"]}},
        {"_id": 0},
    )

    return list(cursor)


def load_dataframe_to_bq_via_cli(df: pd.DataFrame, table_id: str) -> None:
    """
    More reliable than load_table_from_dataframe on some networks.
    Writes CSV then loads with bq CLI.
    """
    tmp_dir = Path("data") / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    csv_path = tmp_dir / "stg_fact_payments.csv"

    # Write CSV
    df.to_csv(csv_path, index=False)

    # bq load (truncate staging table each run)
    cmd = [
        r"C:\Users\winma\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\bq.cmd",
        "load",
        "--replace",
        "--source_format=CSV",
        "--skip_leading_rows=1",
        table_id,
        str(csv_path),
        # Schema definition in the same order as CSV columns
        "event_id:STRING,event_type:STRING,order_id:STRING,vendor:STRING,payment_status:STRING,amount:NUMERIC,currency:STRING,event_time:STRING,ingested_at:TIMESTAMP",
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
    events = extract_payment_events()
    print(f"Extracted payment events: {len(events)}")

    rows = [normalize_payment_event(e) for e in events]
    df = pd.DataFrame(rows)

    # Ensure ingested_at is timestamp type
    df["ingested_at"] = pd.to_datetime(df["ingested_at"], errors="coerce")

    stg_table = f"{GCP_PROJECT_ID}:{BQ_DATASET}.stg_fact_payments"
    load_dataframe_to_bq_via_cli(df, stg_table)
    print(f"Loaded staging table: {stg_table} with {len(df)} rows")

    run_merge("sql/merge/merge_fact_payments.sql")
    print("Merge completed into fact_payments")


if __name__ == "__main__":
    main()