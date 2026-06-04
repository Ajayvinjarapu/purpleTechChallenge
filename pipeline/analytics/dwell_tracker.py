from collections import defaultdict


class DwellTracker:

    def __init__(self):

        self.zone_enter_time = {}

        self.zone_dwell = defaultdict(float)

    def zone_enter(
        self,
        visitor_id,
        zone_name,
        timestamp
    ):

        self.zone_enter_time[
            (visitor_id, zone_name)
        ] = timestamp

    def zone_exit(
        self,
        visitor_id,
        zone_name,
        timestamp
    ):

        key = (
            visitor_id,
            zone_name
        )

        if key not in self.zone_enter_time:
            return

        dwell = (
            timestamp -
            self.zone_enter_time[key]
        ).total_seconds()

        self.zone_dwell[
            zone_name
        ] += dwell

        del self.zone_enter_time[key]