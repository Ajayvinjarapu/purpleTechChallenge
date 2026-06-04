import json

from pipeline.analytics.journey_builder import JourneyBuilder
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

builder = JourneyBuilder()

with open(
    "outputs/events.jsonl",
    "r"
) as f:

    for line in f:

        event = json.loads(line)

        if "visitor_id" not in event:

            event["visitor_id"] = (
                f"VIS_{event['track_id']}"
            )

        builder.process_event(event)

journeys = builder.get_journeys()

print("\nVisitor Journeys")
print("-" * 40)

for visitor, path in journeys.items():

    print(
        visitor,
        "->",
        " -> ".join(path)
    )