import cv2
from datetime import datetime
from pathlib import Path

from ultralytics import YOLO

from pipeline.detectors.entry_detector import EntryDetector
from pipeline.writers.event_bus import EventBus


VIDEOS = [
    {
        "path": "data/Store 1/CAM 3 - entry.mp4",
        "store_id": "STORE_1076",
        "camera_id": "CAM_ENTRY_01",
        "door_y": 570,
        "base_time": "2026-06-04T01:30:00",
    },
    {
        "path": "data/Store 2/entry 1.mp4",
        "store_id": "STORE_2",
        "camera_id": "CAM_ENTRY_02",
        "door_y": 570,
        "base_time": "2026-06-04T01:30:00",
    },
    {
        "path": "data/Store 2/entry 2.mp4",
        "store_id": "STORE_2",
        "camera_id": "CAM_ENTRY_03",
        "door_y": 570,
        "base_time": "2026-06-04T01:30:00",
    },
]


def process_video(model, video_config):
    detector = EntryDetector()
    event_bus = EventBus()
    cap = cv2.VideoCapture(video_config["path"])
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    base_time = datetime.fromisoformat(video_config["base_time"])
    count = 0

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
            verbose=False,
        )

        boxes = results[0].boxes
        if boxes.id is None:
            continue

        frame_no = cap.get(cv2.CAP_PROP_POS_FRAMES)
        event_time = datetime.fromtimestamp(
            base_time.timestamp() + frame_no / fps
        ).isoformat()

        for box, track_id in zip(boxes.xyxy, boxes.id):
            track_id = int(track_id)
            x1, y1, x2, y2 = map(int, box)
            foot_y = int(y2)
            event_type = detector.process_track(
                track_id,
                foot_y,
                door_y=video_config["door_y"],
            )

            if event_type is None:
                continue

            event_bus.publish(
                {
                    "event_type": event_type,
                    "track_id": track_id,
                    "store_id": video_config["store_id"],
                    "camera_id": video_config["camera_id"],
                    "event_time": event_time,
                    "confidence": 0.85,
                    "is_staff": False,
                },
                "entry_events.jsonl",
            )
            count += 1

    cap.release()
    return count


def main():
    output_file = Path("outputs/entry_events.jsonl")
    output_file.parent.mkdir(exist_ok=True)
    output_file.write_text("", encoding="utf-8")

    model = YOLO("yolov8n.pt")
    total = 0

    for video_config in VIDEOS:
        total += process_video(model, video_config)

    print(f"Entry events written: {total}")


if __name__ == "__main__":
    main()
