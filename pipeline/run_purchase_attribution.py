from pipeline.analytics.purchase_attribution import PurchaseAttribution

from pipeline.analytics.session_builder import SessionBuilder

from pipeline.analytics.intent_engine import IntentEngine
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

builder = SessionBuilder()

intent_engine = IntentEngine()

sessions = builder.get_sessions()

attrib = PurchaseAttribution(
    "data/POS - sample transactionsb1e826f.csv"
)

print("\nPURCHASE ATTRIBUTION")
print("-" * 50)

for visitor_id, session in sessions.items():

    score = intent_engine.calculate(
        session
    )

    result = attrib.attribute_purchase(
        visitor_id,
        score
    )

    if result:

        print(result)