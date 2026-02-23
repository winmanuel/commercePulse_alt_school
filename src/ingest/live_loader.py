import json
import os
from pathlib import Path
from typing import Dict, Any

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "commercepulse")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "events_raw")


def upsert_event(col, event: Dict[str, Any]) -> None:
    """
    Live events must be stored exactly as received and upserted by event_id.
    """
    event_id = event.get("event_id")
    if not event_id:
        # Skip malformed event; in production you'd log this.
        return

    col.update_one(
        {"event_id": event_id},
        {"$set": event},
        upsert=True,
    )


def load_events_file(events_file: Path) -> Dict[str, int]:
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]

    inserted = 0
    updated = 0
    total = 0

    with events_file.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            total += 1
            event = json.loads(line)

            res = col.update_one(
                {"event_id": event["event_id"]},
                {"$set": event},
                upsert=True,
            )
            if res.upserted_id is not None:
                inserted += 1
            else:
                updated += 1

    return {"total_lines": total, "inserted": inserted, "updated": updated}


def main():
    live_root = Path("data/live_events")
    # Load all events.jsonl under live_root
    files = sorted(live_root.glob("*/*events.jsonl"))
    if not files:
        files = sorted(live_root.glob("*/events.jsonl"))

    if not files:
        print("No live event files found under data/live_events")
        return

    for fp in files:
        stats = load_events_file(fp)
        print(f"{fp}: {stats}")


if __name__ == "__main__":
    main()