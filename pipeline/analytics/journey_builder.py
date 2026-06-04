from collections import defaultdict


class JourneyBuilder:

    def __init__(self):

        self.journeys = defaultdict(list)

    def process_event(self, event):

        visitor_id = event["visitor_id"]

        event_type = event["event_type"]

        zone_name = event.get("zone_name")

        if event_type == "zone_entered":

            self.journeys[
                visitor_id
            ].append(zone_name)

    def get_journeys(self):

        return self.journeys