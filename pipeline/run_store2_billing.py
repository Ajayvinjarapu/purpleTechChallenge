import cv2
import json
from datetime import datetime
from pathlib import Path

from ultralytics import YOLO

from pipeline.config.zones import STORE2_BILLING_ZONE
from pipeline.detectors.billing_detector import BillingDetector
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

model = YOLO("yolov8n.pt")

billing_detector = BillingDetector(
    STORE2_BILLING_ZONE['BILLING_COUNTER']
)

VIDEO_PATH = r"data/Store 2/billing_area.mp4"

OUTPUT_FILE = "outputs/billing_events.jsonl"
Path(OUTPUT_FILE).parent.mkdir(exist_ok=True)
Path(OUTPUT_FILE).write_text("", encoding="utf-8")

cap = cv2.VideoCapture(VIDEO_PATH)
fps = cap.get(cv2.CAP_PROP_FPS) or 25
base_time = datetime.fromisoformat("2026-06-04T01:30:00")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    results = model.track(
        frame,
        persist=True,
        classes=[0],
        tracker="bytetrack.yaml",
        conf=0.35,
        verbose=False
    )

    boxes = results[0].boxes

    if boxes.id is not None:
        frame_no = cap.get(cv2.CAP_PROP_POS_FRAMES)
        event_time = datetime.fromtimestamp(
            base_time.timestamp()
            + frame_no / fps
        ).isoformat()

        for box, track_id in zip(
            boxes.xyxy,
            boxes.id
        ):

            track_id = int(track_id)

            x1, y1, x2, y2 = map(
                int,
                box
            )

            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            event_type = billing_detector.update_track(
                track_id,
                cx,
                cy
            )

            if event_type is not None:

                event = {

                    "event_type": event_type,

                    "track_id": track_id,

                    "event_time":
                        event_time
                }

                event_bus.publish(
                    event,
                    "billing_events.jsonl"
                )

                print(
                    event_type,
                    "| Track=",
                    track_id
                )

cap.release()

print(
    "Events written to",
    OUTPUT_FILE
)
