import os
import subprocess
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient
from google.cloud import bigquery

from src.transform.normalize import normalize_refund_event

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION")

GCP_PROJECT_ID = (os.getenv("GCP_PROJECT_ID") or "").strip()
BQ_DATASET = (os.getenv("BQ_DATASET") or "").strip()

BQ_CMD = r"C:\Users\winma\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\bq.cmd"


def extract_refund_events() -> List[Dict[str, Any]]:
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]
    cursor = col.find(
        {"event_type": {"$in": ["historical_refund", "refund_created", "refund_processed"]}},
        {"_id": 0},
    )
    return list(cursor)


def load_df_to_bq_staging(df: pd.DataFrame, table_id: str) -> None:
    tmp_dir = Path("data") / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    csv_path = tmp_dir / "stg_fact_refunds.csv"

    df.to_csv(csv_path, index=False)

    cmd = [
        BQ_CMD,
        "load",
        "--replace",
        "--source_format=CSV",
        "--skip_leading_rows=1",
        table_id,
        str(csv_path),
        "event_id:STRING,event_type:STRING,order_id:STRING,vendor:STRING,refund_status:STRING,refund_amount:NUMERIC,currency:STRING,refunded_at:STRING,is_partial:BOOL,items_json:STRING,event_time:STRING,ingested_at:TIMESTAMP",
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
    events = extract_refund_events()
    print(f"Extracted refund events: {len(events)}")

    rows = [normalize_refund_event(e) for e in events]
    df = pd.DataFrame(rows)
    df["ingested_at"] = pd.to_datetime(df["ingested_at"], errors="coerce")

    stg_table = f"{GCP_PROJECT_ID}:{BQ_DATASET}.stg_fact_refunds"
    load_df_to_bq_staging(df, stg_table)
    print(f"Loaded staging table: {stg_table} with {len(df)} rows")

    run_merge("sql/merge/merge_fact_refunds.sql")
    print("Merge completed into fact_refunds")


if __name__ == "__main__":
    main()