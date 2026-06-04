import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI()

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"


def load_json(filename):
    path = OUTPUTS / filename
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"{filename} has not been generated"
        )
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_jsonl(filename):
    path = OUTPUTS / filename
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"{filename} has not been generated"
        )
    with path.open("r", encoding="utf-8") as handle:
        return [
            json.loads(line)
            for line in handle
            if line.strip()
        ]


@app.get("/")
def home():

    return {
        "message":
            "Purplle Retail Analytics API",
        "endpoints": [
            "/dashboard",
            "/metrics",
            "/zones",
            "/sessions",
            "/events",
            "/health"
        ]
    }


@app.get("/dashboard")
def dashboard():

    return load_json("dashboard.json")


@app.get("/metrics")
def metrics():

    data = load_json("dashboard.json")

    return {

        "footfall":
            data["footfall"],

        "engaged":
            data["engaged"],

        "billing":
            data["billing"],

        "event_count":
            data.get("event_count", 0),

        "engagement_rate":
            data.get("engagement_rate", 0),

        "conversion_rate":
            data["conversion_rate"],

        "avg_session_seconds":
            data.get("avg_session_seconds", 0),

        "avg_zone_dwell_seconds":
            data.get("avg_zone_dwell_seconds", 0),

        "avg_billing_queue_seconds":
            data.get("avg_billing_queue_seconds", 0)
    }


@app.get("/zones")
def zones():

    data = load_json("dashboard.json")

    return data[
        "zone_ranking"
    ]


@app.get("/sessions")
def sessions():

    data = load_json("dashboard.json")

    return data[
        "visitor_sessions"
    ]


@app.get("/events")
def events():

    return load_jsonl("events.jsonl")


@app.get("/insights")
def insights():

    data = load_json("dashboard.json")
    return {
        "insights": data.get("insights", []),
        "zone_performance": data.get("zone_performance", []),
        "event_type_counts": data.get("event_type_counts", {})
    }


@app.get("/health")
def health():

    events_path = OUTPUTS / "events.jsonl"
    dashboard_path = OUTPUTS / "dashboard.json"

    return {
        "status": "ok",
        "events_jsonl": events_path.exists(),
        "dashboard_json": dashboard_path.exists()
    }
