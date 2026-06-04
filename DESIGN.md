# Design

## Architecture

The solution is organized as a small offline analytics pipeline plus a read-only API:

1. Detector scripts read store videos and produce raw JSONL events.
2. Detector classes apply spatial rules for entry lines, shelf zones, and billing zones.
3. `outputs/merged_events.jsonl` combines and de-duplicates raw event streams.
4. `pipeline/build_submission_events.py` normalizes events into the required challenge schema and derives `ZONE_DWELL`, `BILLING_QUEUE_DWELL`, `HIGH_INTENT_SIGNAL`, and `OPPORTUNITY_LOSS` events.
5. Analytics modules build sessions, intent scores, dwell metrics, zone conversion, funnel metrics, POS context, and dashboard JSON.
6. `app/main.py` serves the generated artifacts through FastAPI.

## Event Quality

Events are emitted only after a state change is stable:

- Entry uses a door-line state machine with pixel hysteresis.
- Zone movement requires 10 consecutive frames in the candidate zone.
- Billing queue transitions require stable confirmation frames before queue join/exit.
- Re-entry is supported because entry/exit are modeled as inside/outside transitions.
- Staff tracks are excluded when detector calls receive `is_staff=True`.

The final JSONL file keeps confidence values and metadata instead of dropping lower-confidence detections. This follows the challenge guidance that low-confidence events should not be silently suppressed.

## Event Schema

Every final event in `outputs/events.jsonl` includes:

- `event_id`
- `store_id`
- `camera_id`
- `visitor_id`
- `event_type`
- `timestamp`
- `zone_id`
- `dwell_ms`
- `is_staff`
- `confidence`
- `metadata`

Raw event names are mapped to challenge-facing names such as `ZONE_ENTER`, `ZONE_EXIT`, `BILLING_QUEUE_JOIN`, and `BILLING_QUEUE_EXIT`.

## Analytics

Sessions are keyed by stable visitor IDs derived from tracker IDs. The analytics layer computes:

- Footfall and engaged visitors
- Billing visitors and conversion rate
- High-intent visitors
- Lost customers
- Zone ranking and zone conversion
- Average zone dwell and billing queue dwell
- Event-type quality mix
- POS sales context and top brands
- Visitor sessions with zones, billing status, and intent score

## API

The FastAPI app is intentionally read-only. It serves already generated artifacts so evaluation is deterministic and does not require rerunning video inference.

Endpoints are rooted at project-relative paths, so the API works when launched from the repository root or another current working directory.

## Production Readiness

Production-focused safeguards included:

- Schema validation for final JSONL.
- Stable event transitions to reduce duplicate noise.
- Staff exclusion hooks in detectors.
- Re-entry support in entry detection.
- Root-relative artifact loading in API.
- Clear separation between raw detector output and normalized submission output.

## AI-Assisted Decisions

AI assistance was used to audit the challenge PDF, identify mandatory deliverables, and prioritize the highest scoring gaps under time pressure. The main AI-assisted engineering decisions were:

- Normalize `outputs/events.jsonl` to the PDF-required event schema rather than leaving it as a billing-only raw stream.
- Add an explicit validator so JSONL formatting and required fields can be checked before submission.
- Prefer deterministic API responses from generated artifacts instead of running model inference inside API requests.
- Strengthen edge-case handling for re-entry and boundary jitter in the detectors.
- Document model, schema, and API tradeoffs in separate files to match the submission rubric.

Human review should still verify calibrated polygons and run the detector scripts on the final videos when time allows.
