import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
EVENTS_FILE = OUTPUTS / "events.jsonl"
POS_FILE = ROOT / "data" / "POS - sample transactionsb1e826f.csv"
DASHBOARD_FILE = OUTPUTS / "dashboard.json"


def parse_dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def read_events():
    with EVENTS_FILE.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def read_pos_summary():
    if not POS_FILE.exists():
        return {
            "total_sales": 0,
            "orders": 0,
            "top_brands": [],
        }

    total_sales = 0.0
    orders = set()
    brand_sales = defaultdict(float)

    with POS_FILE.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            amount = float(row.get("total_amount") or 0)
            brand = row.get("brand_name") or "Unknown"
            orders.add(row.get("order_id"))
            total_sales += amount
            brand_sales[brand] += amount

    top_brands = [
        {
            "brand": brand,
            "sales": round(sales, 2),
        }
        for brand, sales in sorted(
            brand_sales.items(),
            key=lambda item: item[1],
            reverse=True,
        )[:8]
    ]

    return {
        "total_sales": round(total_sales, 2),
        "orders": len(orders),
        "top_brands": top_brands,
    }


def build_sessions(events):
    sessions = {}

    for event in events:
        visitor_id = event["visitor_id"]
        session = sessions.setdefault(
            visitor_id,
            {
                "visitor_id": visitor_id,
                "first_seen": event["timestamp"],
                "last_seen": event["timestamp"],
                "zones": [],
                "unique_zones": [],
                "zone_dwell_ms": defaultdict(int),
                "billing": False,
                "billing_queue_ms": 0,
                "event_count": 0,
                "event_types": Counter(),
                "intent_score": 0,
                "intent_label": "low",
                "lost_opportunity": False,
            },
        )

        session["first_seen"] = min(session["first_seen"], event["timestamp"])
        session["last_seen"] = max(session["last_seen"], event["timestamp"])
        session["event_count"] += 1
        session["event_types"][event["event_type"]] += 1

        zone_id = event.get("zone_id")
        if event["event_type"] == "ZONE_ENTER" and zone_id:
            session["zones"].append(zone_id)
            if zone_id not in session["unique_zones"]:
                session["unique_zones"].append(zone_id)

        if event["event_type"] == "ZONE_DWELL" and zone_id:
            session["zone_dwell_ms"][zone_id] += int(event["dwell_ms"])

        if event["event_type"] in {"BILLING_QUEUE_JOIN", "BILLING_QUEUE_DWELL"}:
            session["billing"] = True

        if event["event_type"] == "BILLING_QUEUE_DWELL":
            session["billing_queue_ms"] += int(event["dwell_ms"])

        if event["event_type"] == "OPPORTUNITY_LOSS":
            session["lost_opportunity"] = True

    for session in sessions.values():
        total_dwell_ms = sum(session["zone_dwell_ms"].values())
        intent_score = min(
            100,
            len(session["zones"]) * 12
            + int(total_dwell_ms / 10000)
            + (35 if session["billing"] else 0),
        )
        session["intent_score"] = intent_score
        if intent_score >= 75:
            session["intent_label"] = "high"
        elif intent_score >= 45:
            session["intent_label"] = "medium"

        start = parse_dt(session["first_seen"])
        end = parse_dt(session["last_seen"])
        session["duration_seconds"] = round(
            max(0, (end - start).total_seconds()),
            2,
        )
        session["total_zone_dwell_seconds"] = round(total_dwell_ms / 1000, 2)
        session["billing_queue_seconds"] = round(
            session["billing_queue_ms"] / 1000,
            2,
        )
        session["zone_dwell_seconds"] = {
            zone: round(ms / 1000, 2)
            for zone, ms in session["zone_dwell_ms"].items()
        }
        session["event_types"] = dict(session["event_types"])
        session["zone_dwell_ms"] = dict(session["zone_dwell_ms"])

    return sessions


def build_dashboard():
    events = read_events()
    sessions = build_sessions(events)

    zone_visits = Counter()
    zone_dwell_ms = defaultdict(int)
    zone_billing_visitors = defaultdict(set)
    event_type_counts = Counter(event["event_type"] for event in events)

    billing_visitors = set()
    engaged_visitors = set()

    for session in sessions.values():
        visitor_id = session["visitor_id"]
        if session["zones"]:
            engaged_visitors.add(visitor_id)
        if session["billing"]:
            billing_visitors.add(visitor_id)
        for zone in session["zones"]:
            zone_visits[zone] += 1
            if session["billing"]:
                zone_billing_visitors[zone].add(visitor_id)
        for zone, seconds in session["zone_dwell_seconds"].items():
            zone_dwell_ms[zone] += int(seconds * 1000)

    footfall = len(sessions)
    engaged = len(engaged_visitors)
    billing = len(billing_visitors)
    high_intent = sum(
        1 for session in sessions.values()
        if session["intent_label"] == "high"
    )
    lost_customers = sum(
        1 for session in sessions.values()
        if session["lost_opportunity"]
    )

    zone_performance = []
    for zone, visits in zone_visits.most_common():
        dwell_seconds = round(zone_dwell_ms[zone] / 1000, 2)
        conversion = 0
        if visits:
            conversion = round(
                len(zone_billing_visitors[zone])
                / visits
                * 100,
                2,
            )
        zone_performance.append(
            {
                "zone_id": zone,
                "visits": visits,
                "total_dwell_seconds": dwell_seconds,
                "avg_dwell_seconds": round(dwell_seconds / visits, 2)
                if visits else 0,
                "billing_conversion_percent": conversion,
            }
        )

    funnel = {
        "footfall": footfall,
        "engaged": engaged,
        "billing": billing,
        "high_intent": high_intent,
        "lost_customers": lost_customers,
    }

    insights = build_insights(
        funnel,
        zone_performance,
        sessions,
        event_type_counts,
    )

    dashboard = {
        "footfall": footfall,
        "engaged": engaged,
        "billing": billing,
        "high_intent": high_intent,
        "conversion_rate": round(billing / footfall * 100, 2)
        if footfall else 0,
        "engagement_rate": round(engaged / footfall * 100, 2)
        if footfall else 0,
        "lost_customers": lost_customers,
        "avg_session_seconds": round(
            sum(s["duration_seconds"] for s in sessions.values()) / footfall,
            2,
        ) if footfall else 0,
        "avg_zone_dwell_seconds": round(
            sum(s["total_zone_dwell_seconds"] for s in sessions.values())
            / max(1, engaged),
            2,
        ),
        "avg_billing_queue_seconds": round(
            sum(s["billing_queue_seconds"] for s in sessions.values())
            / max(1, billing),
            2,
        ),
        "top_zone": zone_performance[0]["zone_id"] if zone_performance else None,
        "zone_ranking": dict(zone_visits),
        "zone_performance": zone_performance,
        "event_type_counts": dict(event_type_counts),
        "funnel": funnel,
        "insights": insights,
        "pos_summary": read_pos_summary(),
        "visitor_sessions": list(sessions.values()),
        "event_count": len(events),
    }

    OUTPUTS.mkdir(exist_ok=True)
    with DASHBOARD_FILE.open("w", encoding="utf-8") as handle:
        json.dump(dashboard, handle, indent=4)

    return dashboard


def build_insights(funnel, zone_performance, sessions, event_type_counts):
    insights = []

    if funnel["footfall"]:
        engagement_rate = round(
            funnel["engaged"] / funnel["footfall"] * 100,
            2,
        )
        conversion_rate = round(
            funnel["billing"] / funnel["footfall"] * 100,
            2,
        )
        insights.append(
            f"Engagement rate is {engagement_rate}% and billing conversion is {conversion_rate}%."
        )

    if zone_performance:
        top_zone = zone_performance[0]
        insights.append(
            f"{top_zone['zone_id']} is the strongest traffic zone with {top_zone['visits']} visits."
        )

        dwell_leader = max(
            zone_performance,
            key=lambda zone: zone["avg_dwell_seconds"],
        )
        insights.append(
            f"{dwell_leader['zone_id']} has the highest average dwell at {dwell_leader['avg_dwell_seconds']} seconds."
        )

    lost = [
        session for session in sessions.values()
        if session["lost_opportunity"]
    ]
    if lost:
        insights.append(
            f"{len(lost)} engaged visitors did not reach billing; prioritize assisted selling in their visited zones."
        )

    queue_dwell_events = event_type_counts.get("BILLING_QUEUE_DWELL", 0)
    if queue_dwell_events:
        insights.append(
            f"Billing queue dwell is measured for {queue_dwell_events} completed queue visits."
        )

    return insights


if __name__ == "__main__":
    result = build_dashboard()
    print("Dashboard generated")
    print(json.dumps(result, indent=2))
