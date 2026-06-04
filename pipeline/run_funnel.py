import json

from pipeline.analytics.session_builder import SessionBuilder
from pipeline.analytics.intent_engine import IntentEngine
from pipeline.analytics.conversion_funnel import ConversionFunnel
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

builder = SessionBuilder()

intent_engine = IntentEngine()

with open(
    "outputs/events.jsonl",
    "r"
) as f:

    for line in f:

        event = json.loads(line)

        visitor_id = (
            f"VIS_{event['track_id']}"
        )

        event_type = (
            event["event_type"]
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

sessions = builder.get_sessions()

funnel = ConversionFunnel()

for session in sessions.values():

    intent_engine.calculate(
        session
    )

    funnel.process_session(
        session
    )

funnel.print_report()