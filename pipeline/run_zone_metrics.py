from pipeline.analytics.zone_metrics import ZoneMetrics

metrics = ZoneMetrics()

metrics.process_file(
    "outputs/events.jsonl"
)

metrics.print_report()