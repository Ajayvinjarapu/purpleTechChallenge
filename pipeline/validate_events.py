import sys

from pipeline.event_schema import validate_jsonl


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "outputs/events.jsonl"
    count = validate_jsonl(path)
    print(f"OK: {count} valid JSONL events in {path}")


if __name__ == "__main__":
    main()
