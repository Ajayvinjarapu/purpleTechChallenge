import json
import uuid
from datetime import datetime, timezone


REQUIRED_EVENT_FIELDS = (
    "event_id",
    "store_id",
    "camera_id",
    "visitor_id",
    "event_type",
    "timestamp",
    "zone_id",
    "dwell_ms",
    "is_staff",
    "confidence",
    "metadata",
)


ZONE_IDS = {
    "SKINCARE_WALL": "SKINCARE",
    "CUSTOMER_BROWSING": "CUSTOMER_BROWSING",
    "MAKEUP_WALL": "MAKEUP_WALL",
    "MAKEUP_ISLAND": "MAKEUP_ISLAND",
    "BILLING_COUNTER": "BILLING",
}


EVENT_TYPE_MAP = {
    "entry": "ENTRY",
    "exit": "EXIT",
    "zone_entered": "ZONE_ENTER",
    "zone_exited": "ZONE_EXIT",
    "billing_enter": "BILLING_QUEUE_JOIN",
    "billing_exit": "BILLING_QUEUE_EXIT",
}


def parse_timestamp(value):
    if not value:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    normalized = str(value).replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def stable_visitor_id(raw_event):
    if raw_event.get("visitor_id"):
        return raw_event["visitor_id"]
    if raw_event.get("id_token"):
        return f"VIS_{raw_event['id_token']}"
    if raw_event.get("track_id") is not None:
        return f"VIS_{raw_event['track_id']}"
    return f"VIS_{uuid.uuid4().hex[:8]}"


def normalize_event(raw_event, default_store_id="STORE_1076"):
    raw_type = raw_event.get("event_type", "")
    event_type = EVENT_TYPE_MAP.get(raw_type, raw_type.upper())
    zone_name = raw_event.get("zone_name")
    zone_id = raw_event.get("zone_id") or ZONE_IDS.get(zone_name)
    raw_metadata = raw_event.get("metadata") or {}

    if event_type.startswith("BILLING"):
        zone_id = zone_id or "BILLING"
    if event_type in {"ENTRY", "EXIT"}:
        zone_id = zone_id or None

    timestamp = parse_timestamp(
        raw_event.get("timestamp")
        or raw_event.get("event_time")
        or raw_event.get("event_timestamp")
    )

    metadata = {
        **raw_metadata,
        "queue_depth": raw_event.get("queue_depth", raw_metadata.get("queue_depth")),
        "sku_zone": raw_event.get("sku_zone") or raw_metadata.get("sku_zone") or zone_id,
        "zone_name": zone_name or raw_metadata.get("zone_name"),
        "track_id": raw_event.get("track_id", raw_metadata.get("track_id")),
        "source_event_type": raw_type,
        "reentry_candidate": bool(
            raw_event.get("reentry_candidate", raw_metadata.get("reentry_candidate", False))
        ),
        "face_hidden": raw_event.get("is_face_hidden", raw_metadata.get("face_hidden")),
        "age_bucket": raw_event.get("age_bucket", raw_metadata.get("age_bucket")),
        "gender": raw_event.get("gender")
        or raw_event.get("gender_pred")
        or raw_metadata.get("gender"),
    }

    return {
        "event_id": raw_event.get("event_id") or str(uuid.uuid4()),
        "store_id": raw_event.get("store_id") or raw_event.get("store_code") or default_store_id,
        "camera_id": raw_event.get("camera_id") or infer_camera_id(event_type),
        "visitor_id": stable_visitor_id(raw_event),
        "event_type": event_type,
        "timestamp": timestamp,
        "zone_id": zone_id,
        "dwell_ms": int(raw_event.get("dwell_ms") or 0),
        "is_staff": bool(raw_event.get("is_staff", False)),
        "confidence": float(raw_event.get("confidence", 0.85)),
        "metadata": metadata,
    }


def infer_camera_id(event_type):
    if event_type in {"ENTRY", "EXIT"}:
        return "CAM_ENTRY_01"
    if event_type.startswith("BILLING"):
        return "CAM_BILLING_01"
    return "CAM_ZONE_01"


def validate_event(event):
    missing = [field for field in REQUIRED_EVENT_FIELDS if field not in event]
    if missing:
        raise ValueError(f"missing fields: {missing}")
    if not isinstance(event["metadata"], dict):
        raise ValueError("metadata must be an object")
    if not isinstance(event["is_staff"], bool):
        raise ValueError("is_staff must be boolean")
    if not isinstance(event["dwell_ms"], int):
        raise ValueError("dwell_ms must be integer")
    if not isinstance(event["confidence"], (int, float)):
        raise ValueError("confidence must be numeric")
    datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))


def validate_jsonl(path):
    count = 0
    event_ids = set()
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                raise ValueError(f"blank line at {line_number}")
            event = json.loads(line)
            validate_event(event)
            if event["event_id"] in event_ids:
                raise ValueError(f"duplicate event_id at line {line_number}")
            event_ids.add(event["event_id"])
            count += 1
    return count
