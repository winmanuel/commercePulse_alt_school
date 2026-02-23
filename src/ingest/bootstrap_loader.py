import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Tuple

from dotenv import load_dotenv
from pymongo import MongoClient

from src.ingest.utils import stable_event_id, utc_now_iso

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "commercepulse")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "events_raw")

BOOTSTRAP_DIR = Path("data/bootstrap")

FILE_TO_EVENT_TYPE = {
    "orders_2023.json": "historical_order",
    "payments_2023.json": "historical_payment",
    "shipments_2023.json": "historical_shipment",
    "refunds_2023.json": "historical_refund",
}

DEFAULT_VENDOR = "unknown_vendor"


def iter_json_array(filepath: Path) -> Iterable[Dict[str, Any]]:
    with filepath.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"{filepath.name} must contain a JSON array of records.")
    for rec in data:
        if isinstance(rec, dict):
            yield rec
        else:
            yield {"_raw": rec}


def guess_event_time(record: Dict[str, Any]) -> str:
    """
    Minimal logic only. We try common timestamp fields; otherwise set to epoch.
    We're not cleaning data here — just picking a reasonable 'event_time' field.
    """
    for key in ["created_at", "createdAt", "paid_at", "paidAt", "refunded_at", "refundedAt"]:
        if key in record and record[key]:
            # Keep as-is; we will normalize later in Pandas.
            return str(record[key])
    if "ts" in record and record["ts"]:
        return str(record["ts"])
    if "timestamp" in record and record["timestamp"]:
        return str(record["timestamp"])
    # fallback
    return "1970-01-01T00:00:00Z"


def detect_vendor(record: Dict[str, Any]) -> str:
    # If record includes vendor, keep it; otherwise default.
    return str(record.get("vendor") or record.get("source_vendor") or DEFAULT_VENDOR)


def wrap_as_event(event_type: str, record: Dict[str, Any]) -> Dict[str, Any]:
    vendor = detect_vendor(record)
    event_time = guess_event_time(record)
    ingested_at = utc_now_iso()

    event_id = stable_event_id(event_type=event_type, vendor=vendor, event_time=event_time, payload=record)

    return {
        "event_id": event_id,
        "event_type": event_type,
        "event_time": event_time,
        "vendor": vendor,
        "payload": record,       # store untouched
        "ingested_at": ingested_at,
    }


def load_file(col, filename: str) -> Tuple[int, int]:
    filepath = BOOTSTRAP_DIR / filename
    event_type = FILE_TO_EVENT_TYPE[filename]

    inserted = 0
    updated = 0

    for record in iter_json_array(filepath):
        event = wrap_as_event(event_type, record)
        res = col.update_one(
            {"event_id": event["event_id"]},
            {"$setOnInsert": event},
            upsert=True,
        )
        if res.upserted_id is not None:
            inserted += 1
        else:
            updated += 1

    return inserted, updated


def main():
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]

    totals = {"inserted": 0, "updated": 0}

    for filename in FILE_TO_EVENT_TYPE.keys():
        ins, upd = load_file(col, filename)
        totals["inserted"] += ins
        totals["updated"] += upd
        print(f"{filename}: inserted={ins}, already_present={upd}")

    print("TOTAL:", totals)


if __name__ == "__main__":
    main()