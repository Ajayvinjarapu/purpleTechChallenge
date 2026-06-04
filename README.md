# Purplle Retail Analytics Challenge

Computer-vision pipeline and analytics API for store journey events, zone engagement, billing intent, and dashboard metrics.

## Mandatory Deliverables

- Final event log: `outputs/events.jsonl`
- README: `README.md`
- Design notes: `DESIGN.md`
- Engineering choices: `CHOICES.md`
- API app: `app/main.py`
- Dashboard data: `outputs/dashboard.json`

## What The Solution Does

- Detects person tracks from the supplied CCTV clips using YOLOv8 + ByteTrack.
- Emits structured journey events for zone movement and billing queue activity.
- Excludes staff tracks when staff labels are supplied to detector calls.
- Handles re-entry by treating entry/exit as state transitions, not one-time track flags.
- Debounces zone and billing changes to reduce event spam from boundary jitter.
- Builds visitor sessions, intent scores, conversion metrics, zone ranking, and lost-customer counts.
- Serves analytics through FastAPI endpoints.

## Final Event Log

`outputs/events.jsonl` is valid JSONL with one JSON object per line. Each event includes the required challenge fields:

```json
{
  "event_id": "uuid-v4",
  "store_id": "STORE_1076",
  "camera_id": "CAM_ZONE_01",
  "visitor_id": "VIS_43",
  "event_type": "ZONE_ENTER",
  "timestamp": "2026-06-03T20:16:06.441Z",
  "zone_id": "CUSTOMER_BROWSING",
  "dwell_ms": 0,
  "is_staff": false,
  "confidence": 0.85,
  "metadata": {}
}
```

Current generated artifact: `outputs/events.jsonl` contains 143 validated events. These are generated from 105 raw detector transitions plus derived dwell, queue, high-intent, and opportunity-loss events.

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

The repository already includes `yolov8n.pt` and generated output artifacts for review.

## Run Pipeline

```bash
python -m pipeline.run_entry_detectors
python -m pipeline.run_store1_cam1_zone
python -m pipeline.run_store2_billing
python -m pipeline.run_all
python -m pipeline.validate_events outputs/events.jsonl
```

The detector commands generate raw events from video. `pipeline.run_all` then merges raw detector JSONL files, builds the normalized submission event log, validates it, and rebuilds `outputs/dashboard.json`.

## Run API

```bash
uvicorn app.main:app --reload
```

Useful endpoints:

- `GET /health` - artifact availability
- `GET /dashboard` - full dashboard payload
- `GET /metrics` - footfall, engagement, billing, conversion
- `GET /zones` - zone ranking
- `GET /sessions` - visitor sessions and intent
- `GET /events` - normalized event log as JSON
- `GET /insights` - generated business insights, zone performance, and event mix

## Notes For Reviewers

The raw detector outputs are retained in `outputs/zone_events.jsonl`, `outputs/billing_events.jsonl`, and `outputs/merged_events.jsonl`. The submission file is `outputs/events.jsonl`, rebuilt from merged detector events and normalized to the required event schema.
