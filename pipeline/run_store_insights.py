from pipeline.analytics.store_insights import StoreInsights

dashboard = {

    "conversion_rate": 28,

    "top_zone":
        "SKINCARE_WALL",

    "avg_dwell":
        35
}

insights = StoreInsights()

for item in insights.generate(
    dashboard
):
    print(item)