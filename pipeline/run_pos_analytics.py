from pipeline.analytics.pos_analyzer import POSAnalyzer
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()
analyzer = POSAnalyzer(
    "data/POS - sample transactionsb1e826f.csv"
)

print(
    "\nTotal Sales:"
)

print(
    analyzer.total_sales()
)

print(
    "\nTop Brands:"
)

print(
    analyzer.top_brands()
)