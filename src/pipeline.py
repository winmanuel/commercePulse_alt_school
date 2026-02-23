import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "commercepulse")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "events_raw")


def main():
    client = MongoClient(MONGO_URI)
    collection = client[MONGO_DB][MONGO_COLLECTION]

    now = datetime.now(timezone.utc).isoformat()

    test_event = {
        "event_id": "test_event_001",
        "event_type": "test",
        "event_time": now,
        "vendor": "test_vendor",
        "payload": {"message": "MongoDB connection works"},
        "ingested_at": now,
    }

    # idempotent write
    collection.update_one(
        {"event_id": test_event["event_id"]},
        {"$set": test_event},
        upsert=True,
    )

    doc = collection.find_one({"event_id": "test_event_001"}, {"_id": 0})
    print("Inserted and Retrieved:", doc)


if __name__ == "__main__":
    main()