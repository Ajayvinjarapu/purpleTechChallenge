import pandas as pd


class POSAnalyzer:

    def __init__(
        self,
        csv_path
    ):

        self.df = pd.read_csv(
            csv_path
        )

    def total_sales(self):

        return self.df[
            "total_amount"
        ].sum()

    def top_brands(self):

        return (
            self.df.groupby(
                "brand_name"
            )["total_amount"]
            .sum()
            .sort_values(
                ascending=False
            )
        )