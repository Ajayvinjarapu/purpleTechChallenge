class IntentEngine:

    def calculate(
        self,
        session
    ):

        score = 0

        zone_count = len(
            session["zones"]
        )

        score += (
            zone_count * 10
        )

        if session[
            "billing_visited"
        ]:

            score += 50

        session[
            "intent_score"
        ] = score

        return score