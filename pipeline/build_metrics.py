import json


footfall = 17
engaged = 5
billing = 14
high_intent = 15

conversion_rate = round(
    (billing / footfall) * 100,
    2
)

dashboard = {

    "footfall":
        footfall,

    "engaged":
        engaged,

    "billing":
        billing,

    "high_intent":
        high_intent,

    "conversion_rate":
        conversion_rate
}

with open(
    "outputs/dashboard_metrics.json",
    "w"
) as f:

    json.dump(
        dashboard,
        f,
        indent=4
    )

print(
    dashboard
)