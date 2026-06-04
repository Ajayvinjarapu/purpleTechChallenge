import pandas as pd


class PurchaseAttribution:

    def __init__(self, csv_path):

        self.df = pd.read_csv(csv_path)

    def top_brand(self):

        brand_sales = (

            self.df.groupby(
                "brand_name"
            )["total_amount"]

            .sum()

            .sort_values(
                ascending=False
            )
        )

        return brand_sales.index[0]

    def attribute_purchase(
        self,
        visitor_id,
        intent_score
    ):

        if intent_score < 50:

            return None

        return {

            "visitor_id":
                visitor_id,

            "likely_brand":
                self.top_brand(),

            "confidence":
                min(
                    0.95,
                    intent_score / 100
                )
        }