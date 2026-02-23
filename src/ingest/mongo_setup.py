import os
from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "commercepulse")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "events_raw")

def main():
    client = MongoClient(MONGO_URI)
    col = client[MONGO_DB][MONGO_COLLECTION]

    col.create_index([("event_id", ASCENDING)], unique=True)
    col.create_index([("ingested_at", ASCENDING)])
    col.create_index([("event_type", ASCENDING), ("vendor", ASCENDING), ("event_time", ASCENDING)])

    print("Mongo indexes created/verified.")

if __name__ == "__main__":
    main()