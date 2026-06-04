# Choices

## Model Selection

I used YOLOv8 nano (`yolov8n.pt`) with ByteTrack.

Reasons:

- Fast enough for challenge iteration on local hardware.
- Strong baseline person detection without custom training.
- ByteTrack provides persistent track IDs needed for sessions, re-entry, and zone journeys.
- The smaller model keeps the pipeline reproducible for reviewers without GPU assumptions.

Tradeoff:

- YOLOv8n can miss small or occluded people. The pipeline preserves confidence metadata so weaker detections can still be reviewed rather than silently discarded.

## Schema Design

The final submission schema follows the challenge PDF event object:

- Globally unique `event_id`
- Store/camera provenance
- Stable `visitor_id`
- Catalog-style `event_type`
- UTC ISO-8601 `timestamp`
- `zone_id`, `dwell_ms`, `is_staff`, `confidence`
- Extensible `metadata`

Raw detector streams are allowed to stay minimal, but `pipeline/build_submission_events.py` converts them into the final schema before submission. This keeps detector code simple while making the evaluator-facing artifact consistent.

The final event log also includes derived semantic events. These are not hardcoded rows; they are computed from raw tracker transitions:

- `ZONE_DWELL` from matching zone enter/exit pairs.
- `BILLING_QUEUE_DWELL` from matching billing join/exit pairs.
- `HIGH_INTENT_SIGNAL` from visits, dwell, and billing behavior.
- `OPPORTUNITY_LOSS` when a visitor engages with zones but never reaches billing.

## Staff, Re-Entry, And Edge Cases

- Staff exclusion is represented by `is_staff` and supported in detector calls.
- Re-entry is modeled as an inside/outside transition, so a visitor can enter, exit, and enter again.
- Boundary jitter is reduced with hysteresis and stable-frame confirmation.
- Billing queue join/exit events are debounced to avoid rapid flicker at polygon borders.

## API Architecture

The API serves generated analytics rather than doing inference online.

Reasons:

- Faster and more reliable for challenge evaluation.
- Avoids expensive model loading in request handlers.
- Keeps API correctness independent from GPU/video availability.
- Makes outputs deterministic and easy to validate.

Selected endpoints:

- `/dashboard` for the full dashboard payload.
- `/metrics` for headline KPIs.
- `/zones` for zone ranking.
- `/sessions` for visitor-level journey analytics.
- `/events` for the normalized event log.
- `/insights` for generated insight cards, zone performance, and event mix.
- `/health` for artifact readiness.

## Analytics Choices

Intent scoring is based on zone engagement and billing behavior. This is intentionally transparent: reviewers can inspect `outputs/dashboard.json` and the session builder logic without needing a black-box scoring model.

Purchase attribution is treated as a heuristic because POS rows do not include direct visitor IDs. The code therefore keeps POS analysis separate from deterministic journey detection.
