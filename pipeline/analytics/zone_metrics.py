import json
from collections import defaultdict


class ZoneMetrics:

    def __init__(self):

        self.zone_visits = defaultdict(int)

    def process_file(
        self,
        file_path
    ):

        with open(
            file_path,
            "r"
        ) as f:

            for line in f:

                event = json.loads(line)

                if (
                    event["event_type"]
                    == "zone_entered"
                ):

                    zone = event["zone_name"]

                    self.zone_visits[
                        zone
                    ] += 1

    def print_report(self):

        print("\nZone Visit Report")

        print("-" * 30)

        for zone, count in sorted(
            self.zone_visits.items(),
            key=lambda x: x[1],
            reverse=True
        ):

            print(
                f"{zone}: {count}"
            )