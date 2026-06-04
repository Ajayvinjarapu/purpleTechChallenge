from shapely.geometry import Point
from shapely.geometry.polygon import Polygon


class BillingDetector:

    def __init__(self, zone_points, stable_frames=5):

        self.billing_zone = Polygon(
            zone_points
        )

        self.track_state = {}
        self.candidate_state = {}
        self.candidate_count = {}
        self.staff_tracks = set()
        self.stable_frames = stable_frames

    def update_track(
        self,
        track_id,
        x,
        y,
        is_staff=False
    ):
        if is_staff or track_id in self.staff_tracks:
            self.staff_tracks.add(track_id)
            return None

        point = Point(x, y)

        inside = self.billing_zone.contains(
            point
        )

        previous = self.track_state.get(
            track_id,
            False
        )

        if inside == previous:
            self.candidate_state.pop(track_id, None)
            self.candidate_count.pop(track_id, None)
            return None

        if self.candidate_state.get(track_id) != inside:
            self.candidate_state[track_id] = inside
            self.candidate_count[track_id] = 1
            return None

        self.candidate_count[track_id] += 1

        if self.candidate_count[track_id] < self.stable_frames:
            return None

        self.track_state[track_id] = inside
        self.candidate_state.pop(track_id, None)
        self.candidate_count.pop(track_id, None)

        if not previous and inside:
            return "billing_enter"

        if previous and not inside:
            return "billing_exit"

        return None
