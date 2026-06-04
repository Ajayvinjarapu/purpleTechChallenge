from collections import defaultdict


class SessionManager:

    def __init__(self):

        self.sessions = defaultdict(
            lambda: {
                "zones": [],
                "entry_time": None,
                "exit_time": None
            }
        )

    def add_zone_visit(
        self,
        visitor_id,
        zone_name
    ):

        self.sessions[
            visitor_id
        ]["zones"].append(zone_name)

    def get_session(
        self,
        visitor_id
    ):

        return self.sessions[
            visitor_id
        ]