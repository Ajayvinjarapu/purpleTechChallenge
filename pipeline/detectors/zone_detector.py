from shapely.geometry import Point
from shapely.geometry.polygon import Polygon


class ZoneDetector:

    def __init__(self, zones):

        self.zones = {}

        for zone_name, pts in zones.items():
            self.zones[zone_name] = Polygon(pts)

        self.track_zone_state = {}

        self.candidate_zone = {}

        self.candidate_count = {}

        self.staff_tracks = set()

    def get_zone(self, x, y):

        point = Point(x, y)

        for zone_name, polygon in self.zones.items():

            if polygon.contains(point):
                return zone_name

        return None

    def update_track(self, track_id, x, y, is_staff=False):
        if is_staff or track_id in self.staff_tracks:
            self.staff_tracks.add(track_id)
            return None, None

        current_zone = self.get_zone(x, y)

        if track_id not in self.track_zone_state:

            self.track_zone_state[track_id] = current_zone

            return None, None

        stable_zone = self.track_zone_state[track_id]

        if current_zone == stable_zone:

            self.candidate_zone.pop(track_id, None)
            self.candidate_count.pop(track_id, None)

            return None, None

        if track_id not in self.candidate_zone:

            self.candidate_zone[track_id] = current_zone
            self.candidate_count[track_id] = 1

            return None, None

        if self.candidate_zone[track_id] == current_zone:

            self.candidate_count[track_id] += 1

        else:

            self.candidate_zone[track_id] = current_zone
            self.candidate_count[track_id] = 1

            return None, None

        if self.candidate_count[track_id] >= 10:

            previous_zone = stable_zone

            self.track_zone_state[track_id] = current_zone

            self.candidate_zone.pop(track_id, None)
            self.candidate_count.pop(track_id, None)

            return previous_zone, current_zone

        return None, None
