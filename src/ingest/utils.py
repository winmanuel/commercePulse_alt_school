import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_json(obj: Any) -> str:
    """
    Deterministic JSON serialization so the same logical record produces the same hash.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def stable_event_id(event_type: str, vendor: str, event_time: str, payload: Dict[str, Any]) -> str:
    """
    Deterministic event_id for historical records.
    If the same record is loaded again, it produces the same event_id.
    """
    raw = f"{event_type}|{vendor}|{event_time}|{canonical_json(payload)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()