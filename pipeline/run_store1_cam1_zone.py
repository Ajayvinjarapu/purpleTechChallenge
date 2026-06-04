import cv2
import json
from datetime import datetime
from pathlib import Path

from ultralytics import YOLO

from pipeline.config.zones import STORE1_CAM1_ZONES
from pipeline.detectors.zone_detector import ZoneDetector
from pipeline.writers.event_bus import EventBus

event_bus = EventBus()

model = YOLO("yolov8n.pt")

zone_detector = ZoneDetector(
    STORE1_CAM1_ZONES
)

VIDEO_PATH = r"data/Store 1/CAM 1 - zone.mp4"

OUTPUT_FILE = "outputs/zone_events.jsonl"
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
            cy = int(y2)

            previous_zone, current_zone = (
                zone_detector.update_track(
                    track_id,
                    cx,
                    cy
                )
            )

            if previous_zone != current_zone:

                if previous_zone:

                    print(
                        f"ZONE_EXIT | Track={track_id} | {previous_zone}"
                    )

                    event = {
                        "event_type":"zone_exited",
                        "track_id":track_id,
                        "zone_name":previous_zone,
                        "event_time":
                            event_time
                    }

                    event_bus.publish(
                        event,
                        "zone_events.jsonl"
                    )

                if current_zone:

                    print(
                        f"ZONE_ENTER | Track={track_id} | {current_zone}"
                    )

                    event = {
                        "event_type":"zone_entered",
                        "track_id":track_id,
                        "zone_name":current_zone,
                        "event_time":
                            event_time
                    }

                    event_bus.publish(
                        event,
                        "zone_events.jsonl"
                    )

cap.release()

print(
    "Events written to",
    OUTPUT_FILE
)
