from pipeline.build_dashboard import build_dashboard
from pipeline.build_dashboard_data import merge_events
from pipeline.build_submission_events import main as build_events
from pipeline.event_schema import validate_jsonl


def main():
    raw_count = merge_events()
    print(f"Merged {raw_count} raw detector events")

    build_events()
    final_count = validate_jsonl("outputs/events.jsonl")
    print(f"Validated {final_count} final submission events")

    dashboard = build_dashboard()
    print(
        "Dashboard ready: "
        f"{dashboard['event_count']} events, "
        f"{dashboard['footfall']} visitors, "
        f"{dashboard['conversion_rate']}% conversion"
    )


if __name__ == "__main__":
    main()
