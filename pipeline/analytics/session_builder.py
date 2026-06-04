class SessionBuilder:

    def __init__(self):

        self.sessions = {}

    def get_or_create(
        self,
        visitor_id
    ):

        if visitor_id not in self.sessions:

            self.sessions[
                visitor_id
            ] = {

                "visitor_id":
                    visitor_id,

                "zones": [],

                "billing_visited":
                    False,

                "intent_score":
                    0
            }

        return self.sessions[
            visitor_id
        ]

    def process_event(
        self,
        event
    ):

        visitor = (
            f"VIS_"
            f"{event['track_id']}"
        )

        session = (
            self.get_or_create(
                visitor
            )
        )

        if (
            event["event_type"]
            ==
            "zone_entered"
        ):

            session[
                "zones"
            ].append(
                event["zone_name"]
            )

        elif (
            event["event_type"]
            ==
            "billing_enter"
        ):

            session[
                "billing_visited"
            ] = True

    def get_sessions(self):

        return self.sessions