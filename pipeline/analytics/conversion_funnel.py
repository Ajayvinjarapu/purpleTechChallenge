class ConversionFunnel:

    def __init__(self):

        self.entered = set()

        self.engaged = set()

        self.billing = set()

        self.high_intent = set()

    def process_session(
        self,
        session
    ):

        visitor = session[
            "visitor_id"
        ]

        self.entered.add(
            visitor
        )

        if len(
            session["zones"]
        ) > 0:

            self.engaged.add(
                visitor
            )

        if session[
            "billing_visited"
        ]:

            self.billing.add(
                visitor
            )

        if session[
            "intent_score"
        ] >= 50:

            self.high_intent.add(
                visitor
            )

    def print_report(self):

        print("\nCONVERSION FUNNEL")
        print("-" * 40)

        print(
            "Entered:",
            len(self.entered)
        )

        print(
            "Engaged:",
            len(self.engaged)
        )

        print(
            "Billing:",
            len(self.billing)
        )

        print(
            "High Intent:",
            len(self.high_intent)
        )