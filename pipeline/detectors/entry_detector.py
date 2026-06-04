class EntryDetector:

    def __init__(self):

        self.track_last_y = {}

        self.track_inside = {}

        self.staff_tracks = set()

    def process_track(
        self,
        track_id,
        foot_y,
        door_y=570,
        is_staff=False,
        hysteresis_px=12
    ):
        if is_staff or track_id in self.staff_tracks:
            self.staff_tracks.add(track_id)
            return None

        previous_y = self.track_last_y.get(track_id)
        previous_inside = self.track_inside.get(track_id)

        event = None

        if foot_y >= door_y + hysteresis_px:
            current_inside = True
        elif foot_y <= door_y - hysteresis_px:
            current_inside = False
        else:
            current_inside = previous_inside

        if previous_y is not None and previous_inside is not None:

            if not previous_inside and current_inside:
                event = "entry"
            elif previous_inside and not current_inside:
                event = "exit"

        self.track_last_y[track_id] = foot_y
        self.track_inside[track_id] = current_inside

        return event
