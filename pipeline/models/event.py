from dataclasses import dataclass, asdict
import uuid
import json


@dataclass
class Event:

    event_id: str

    event_type: str

    visitor_id: str

    store_id: str

    camera_id: str

    timestamp: str

    zone_id: str = None

    zone_name: str = None

    is_staff: bool = False

    confidence: float = 1.0

    metadata: dict = None

    session_id: str = None

    track_id: int = None

    store_code: str = None

    def to_dict(self):

        return asdict(self)


def create_event(
    event_type,
    visitor_id,
    store_id,
    camera_id,
    timestamp,
    zone_id=None,
    zone_name=None,
    metadata=None,
    confidence=1.0
):

    return Event(
        event_id=str(uuid.uuid4()),
        event_type=event_type,
        visitor_id=visitor_id,
        store_id=store_id,
        camera_id=camera_id,
        timestamp=timestamp,
        zone_id=zone_id,
        zone_name=zone_name,
        metadata=metadata or {},
        confidence=confidence
    )