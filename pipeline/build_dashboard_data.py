import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"

FILES = [
    OUTPUTS / "entry_events.jsonl",
    OUTPUTS / "zone_events.jsonl",
    OUTPUTS / "billing_events.jsonl",
]


def event_time(event):
    return (
        event.get("event_time")
        or event.get("timestamp")
        or event.get("event_timestamp")
        or ""
    )


def merge_events():
    merged = []
    seen = set()

    for file_path in FILES:
        if not file_path.exists():
            continue

        with file_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                event = json.loads(line)
                key = json.dumps(event, sort_keys=True)
                if key in seen:
                    continue
                seen.add(key)
                merged.append(event)

    merged.sort(key=event_time)

    OUTPUTS.mkdir(exist_ok=True)
    destination = OUTPUTS / "merged_events.jsonl"
    with destination.open("w", encoding="utf-8") as handle:
        for event in merged:
            handle.write(json.dumps(event, separators=(",", ":")) + "\n")

    return len(merged)


if __name__ == "__main__":
    count = merge_events()
    print(f"Merged {count} raw events")
