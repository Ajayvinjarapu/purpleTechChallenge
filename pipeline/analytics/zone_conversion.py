from collections import defaultdict


class ZoneConversion:

    def __init__(self):

        self.zone_visits = defaultdict(int)

        self.zone_billing = defaultdict(int)

    def process_session(
        self,
        session
    ):

        zones = set(
            session["zones"]
        )

        for zone in zones:

            self.zone_visits[
                zone
            ] += 1

            if session[
                "billing_visited"
            ]:

                self.zone_billing[
                    zone
                ] += 1

    def report(self):

        result = {}

        for zone in self.zone_visits:

            result[zone] = {

                "visits":
                    self.zone_visits[zone],

                "billing":
                    self.zone_billing[zone],

                "conversion":
                    round(

                        self.zone_billing[zone]
                        /
                        self.zone_visits[zone]

                        * 100,

                        2
                    )
            }

        return result