from collections import defaultdict


class FunnelAnalyzer:

    def __init__(self):

        self.entered = set()

        self.zone_visitors = set()

        self.billing_visitors = set()

        self.purchased_visitors = set()

    def visitor_entered(
        self,
        visitor_id
    ):

        self.entered.add(
            visitor_id
        )

    def zone_visited(
        self,
        visitor_id
    ):

        self.zone_visitors.add(
            visitor_id
        )

    def billing_visited(
        self,
        visitor_id
    ):

        self.billing_visitors.add(
            visitor_id
        )

    def purchased(
        self,
        visitor_id
    ):

        self.purchased_visitors.add(
            visitor_id
        )

    def report(self):

        print("\nFUNNEL REPORT")
        print("-" * 40)

        print(
            "Entered:",
            len(self.entered)
        )

        print(
            "Visited Zones:",
            len(self.zone_visitors)
        )

        print(
            "Billing:",
            len(self.billing_visitors)
        )

        print(
            "Purchased:",
            len(self.purchased_visitors)
        )