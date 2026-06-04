class VisitorSession:

    def __init__(self):

        self.visitors = {}

    def start_visit(
        self,
        visitor_id,
        timestamp
    ):

        self.visitors[visitor_id] = {

            "entry_time": timestamp,
            "zones": [],
            "billing": False,
            "exit_time": None
        }

    def add_zone(
        self,
        visitor_id,
        zone_name
    ):

        if visitor_id in self.visitors:

            self.visitors[
                visitor_id
            ]["zones"].append(zone_name)

    def exit_visit(
        self,
        visitor_id,
        timestamp
    ):

        if visitor_id in self.visitors:

            self.visitors[
                visitor_id
            ]["exit_time"] = timestamp