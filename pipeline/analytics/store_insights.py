import json

from pipeline.analytics.store_insights import StoreInsights
from pipeline.analytics.zone_heatmap import ZoneHeatmap


with open(
    "outputs/dashboard_metrics.json",
    "r"
) as f:

    dashboard = json.load(f)

heatmap = ZoneHeatmap()

with open(
    "outputs/merged_events.jsonl",
    "r"
) as f:

    for line in f:

        heatmap.process_event(
            json.loads(line)
        )

zone_report = heatmap.get_report()

engine = StoreInsights()

insights = engine.generate(
    dashboard,
    zone_report
)

print("\nSTORE INSIGHTS")
print("-" * 40)

for item in insights:

    print(item)