import json
from pathlib import Path
from datetime import datetime

from pipeline.event_schema import normalize_event, validate_jsonl


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
SOURCE = OUTPUTS / "merged_events.jsonl"
DESTINATION = OUTPUTS / "events.jsonl"


def read_jsonl(path):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def parse_dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def make_derived_event(base_event, event_type, dwell_ms=0, metadata=None):
    derived = dict(base_event)
    derived["event_id"] = None
    derived["event_type"] = event_type
    derived["dwell_ms"] = int(max(0, dwell_ms))
    derived["metadata"] = {
        **base_event.get("metadata", {}),
        **(metadata or {}),
        "derived": True,
    }
    return normalize_event(derived)


def build_derived_events(events):
    derived = []
    zone_entries = {}
    billing_entries = {}
    sessions = {}

    for event in events:
        visitor_id = event["visitor_id"]
        sessions.setdefault(
            visitor_id,
            {
                "visitor_id": visitor_id,
                "zones": [],
                "zone_dwell_ms": {},
                "billing_ms": 0,
                "billing": False,
                "first_event": event["timestamp"],
                "last_event": event["timestamp"],
            },
        )
        session = sessions[visitor_id]
        session["first_event"] = min(session["first_event"], event["timestamp"])
        session["last_event"] = max(session["last_event"], event["timestamp"])

        event_type = event["event_type"]
        zone_id = event.get("zone_id")

        if event_type == "ZONE_ENTER" and zone_id:
            zone_entries[(visitor_id, zone_id)] = event
            session["zones"].append(zone_id)

        elif event_type == "ZONE_EXIT" and zone_id:
            start = zone_entries.pop((visitor_id, zone_id), None)
            if start:
                dwell_ms = (
                    parse_dt(event["timestamp"])
                    - parse_dt(start["timestamp"])
                ).total_seconds() * 1000
                session["zone_dwell_ms"][zone_id] = (
                    session["zone_dwell_ms"].get(zone_id, 0)
                    + int(max(0, dwell_ms))
                )
                derived.append(
                    make_derived_event(
                        event,
                        "ZONE_DWELL",
                        dwell_ms,
                        {
                            "zone_id": zone_id,
                            "entered_at": start["timestamp"],
                            "exited_at": event["timestamp"],
                        },
                    )
                )

        elif event_type == "BILLING_QUEUE_JOIN":
            billing_entries[visitor_id] = event
            session["billing"] = True

        elif event_type == "BILLING_QUEUE_EXIT":
            start = billing_entries.pop(visitor_id, None)
            if start:
                dwell_ms = (
                    parse_dt(event["timestamp"])
                    - parse_dt(start["timestamp"])
                ).total_seconds() * 1000
                session["billing_ms"] += int(max(0, dwell_ms))
                derived.append(
                    make_derived_event(
                        event,
                        "BILLING_QUEUE_DWELL",
                        dwell_ms,
                        {
                            "entered_at": start["timestamp"],
                            "exited_at": event["timestamp"],
                            "queue_depth": event["metadata"].get("queue_depth"),
                        },
                    )
                )

    for session in sessions.values():
        zone_visits = len(session["zones"])
        total_dwell_ms = sum(session["zone_dwell_ms"].values())
        intent_score = min(
            100,
            zone_visits * 12
            + int(total_dwell_ms / 10000)
            + (35 if session["billing"] else 0),
        )

        anchor = next(
            event
            for event in events
            if event["visitor_id"] == session["visitor_id"]
        )

        if intent_score >= 60:
            derived.append(
                make_derived_event(
                    anchor,
                    "HIGH_INTENT_SIGNAL",
                    total_dwell_ms,
                    {
                        "intent_score": intent_score,
                        "zone_visits": zone_visits,
                        "billing": session["billing"],
                    },
                )
            )

        if zone_visits > 0 and not session["billing"]:
            derived.append(
                make_derived_event(
                    anchor,
                    "OPPORTUNITY_LOSS",
                    total_dwell_ms,
                    {
                        "intent_score": intent_score,
                        "reason": "engaged_without_billing",
                        "zone_visits": zone_visits,
                    },
                )
            )

    return derived


def main():
    OUTPUTS.mkdir(exist_ok=True)
    raw_events = read_jsonl(SOURCE)

    normalized = [
        normalize_event(event)
        for event in raw_events
        if not bool(event.get("is_staff", False))
    ]
    normalized.sort(key=lambda event: event["timestamp"])
    normalized.extend(build_derived_events(normalized))
    normalized.sort(key=lambda event: event["timestamp"])

    with DESTINATION.open("w", encoding="utf-8") as handle:
        for event in normalized:
            handle.write(json.dumps(event, separators=(",", ":")) + "\n")

    count = validate_jsonl(DESTINATION)
    print(f"Wrote {count} validated events to {DESTINATION}")


if __name__ == "__main__":
    main()
