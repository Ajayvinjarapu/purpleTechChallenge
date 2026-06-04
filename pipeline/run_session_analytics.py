import json

from pipeline.analytics.session_builder import SessionBuilder
from pipeline.analytics.intent_engine import IntentEngine
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

builder = SessionBuilder()

intent_engine = IntentEngine()

with open(
    "outputs/events.jsonl",
    "r"
) as f:

    for line in f:

        event = json.loads(
            line
        )

        visitor_id = (
            f"VIS_"
            f"{event['track_id']}"
        )

        event_type = (
            event["event_type"]
        )

        if event_type == "zone_entered":

            builder.add_zone(
                visitor_id,
                event["zone_name"]
            )
        if event_type == "zone_entered":

            builder.add_zone(
                visitor_id,
                event["zone_name"]
            )

        elif event_type == "billing_enter":

            builder.billing_visit(
                visitor_id
            )

sessions = (
    builder.get_sessions()
)

print(
    "\nVISITOR SESSIONS"
)
print(
    "-" * 50
)

for visitor_id, session in sessions.items():

    score = (
        intent_engine.calculate(
            session
        )
    )

    print(
        visitor_id,
        "| Zones:",
        len(session["zones"]),
        "| Intent:",
        score
    )