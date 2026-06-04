class OpportunityLoss:

    def analyze(
        self,
        sessions
    ):

        lost = []

        for session in sessions.values():

            if (
                len(session["zones"]) > 0
                and
                not session["billing_visited"]
            ):

                lost.append(
                    session["visitor_id"]
                )

        return lost