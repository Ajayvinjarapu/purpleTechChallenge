import json
from collections import defaultdict
from datetime import datetime


class DwellMetrics:

    def __init__(self):

        self.zone_entry = {}

        self.zone_dwell = defaultdict(float)

        self.zone_visits = defaultdict(int)

    def process_file(self, file_path):

        with open(file_path, "r") as f:

            for line in f:

                event = json.loads(line)

                visitor = event.get("visitor_id",
                                    f"VIS_{event['track_id']}")

                zone = event["zone_name"]

                ts = datetime.fromisoformat(
                    event["event_time"]
                )

                if event["event_type"] == "zone_entered":

                    self.zone_entry[
                        (visitor, zone)
                    ] = ts

                    self.zone_visits[
                        zone
                    ] += 1

                elif event["event_type"] == "zone_exited":

                    key = (visitor, zone)

                    if key not in self.zone_entry:
                        continue

                    dwell = (
                        ts -
                        self.zone_entry[key]
                    ).total_seconds()

                    self.zone_dwell[
                        zone
                    ] += dwell

                    del self.zone_entry[key]

    def print_report(self):

        print("\nDwell Analytics")
        print("-" * 40)

        for zone in self.zone_visits:

            visits = self.zone_visits[zone]

            total_dwell = self.zone_dwell[zone]

            avg_dwell = (
                total_dwell / visits
                if visits else 0
            )

            print(
                f"{zone} | "
                f"Visits={visits} | "
                f"Avg Dwell={avg_dwell:.2f}s"
            )