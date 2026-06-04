class DashboardMetrics:

    def __init__(self):

        self.metrics = {

            "footfall": 0,

            "engaged": 0,

            "billing": 0,

            "high_intent": 0
        }

    def build(
        self,
        sessions
    ):

        self.metrics[
            "footfall"
        ] = len(
            sessions
        )

        for session in sessions.values():

            if len(
                session["zones"]
            ) > 0:

                self.metrics[
                    "engaged"
                ] += 1

            if session[
                "billing_visited"
            ]:

                self.metrics[
                    "billing"
                ] += 1

            if session[
                "intent_score"
            ] >= 50:

                self.metrics[
                    "high_intent"
                ] += 1

        return self.metrics