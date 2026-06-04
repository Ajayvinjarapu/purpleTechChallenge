from collections import defaultdict


class ZoneHeatmap:

    def __init__(self):

        self.zone_visits = defaultdict(int)

    def process_event(self, event):

        if event["event_type"] == "zone_entered":

            zone = event["zone_name"]

            self.zone_visits[zone] += 1

    def get_report(self):

        return sorted(
            self.zone_visits.items(),
            key=lambda x: x[1],
            reverse=True
        )