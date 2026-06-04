from pipeline.analytics.dwell_metrics import DwellMetrics

metrics = DwellMetrics()

metrics.process_file(
    "outputs/events.jsonl"
)

metrics.print_report()