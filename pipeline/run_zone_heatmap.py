import json

from pipeline.analytics.zone_heatmap import ZoneHeatmap


heatmap = ZoneHeatmap()

with open(
    "outputs/merged_events.jsonl",
    "r"
) as f:

    for line in f:

        event = json.loads(line)

        heatmap.process_event(event)

print("\nZONE RANKING")
print("-" * 40)

for zone, visits in heatmap.get_report():

    print(
        f"{zone}: {visits}"
    )