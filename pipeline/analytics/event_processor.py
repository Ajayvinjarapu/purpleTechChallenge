import json
from datetime import datetime

from pipeline.analytics.session_manager import SessionManager
from pipeline.analytics.dwell_tracker import DwellTracker


class EventProcessor:

    def __init__(self):

        self.session_manager = SessionManager()

        self.dwell_tracker = DwellTracker()

    def process_event(self, event):

        visitor_id = f"VIS_{event['track_id']}"

        event_type = event["event_type"]

        zone_name = event.get("zone_name")

        timestamp = datetime.fromisoformat(
            event["event_time"]
        )

        if event_type == "zone_entered":

            self.session_manager.add_zone_visit(
                visitor_id,
                zone_name
            )

            self.dwell_tracker.zone_enter(
                visitor_id,
                zone_name,
                timestamp
            )

        elif event_type == "zone_exited":

            self.dwell_tracker.zone_exit(
                visitor_id,
                zone_name,
                timestamp
            )