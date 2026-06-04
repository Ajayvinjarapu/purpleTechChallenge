import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DASHBOARD_FILE = ROOT / "outputs" / "dashboard.json"


@st.cache_data
def load_dashboard():
    with DASHBOARD_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


data = load_dashboard()

st.set_page_config(
    page_title="Purplle Retail Analytics",
    layout="wide",
)

st.title("Purplle Retail Analytics")

top = st.columns(6)
top[0].metric("Footfall", data["footfall"])
top[1].metric("Engaged", data["engaged"], f"{data['engagement_rate']}%")
top[2].metric("Billing", data["billing"], f"{data['conversion_rate']}%")
top[3].metric("High Intent", data["high_intent"])
top[4].metric("Lost", data["lost_customers"])
top[5].metric("Events", data["event_count"])

st.subheader("Insights")
for insight in data.get("insights", []):
    st.info(insight)

left, right = st.columns(2)

with left:
    st.subheader("Conversion Funnel")
    funnel_df = pd.DataFrame(
        [
            {"stage": key.replace("_", " ").title(), "visitors": value}
            for key, value in data["funnel"].items()
        ]
    )
    st.bar_chart(funnel_df, x="stage", y="visitors")

with right:
    st.subheader("Event Quality Mix")
    event_df = pd.DataFrame(
        [
            {"event_type": key, "count": value}
            for key, value in data["event_type_counts"].items()
        ]
    ).sort_values("count", ascending=False)
    st.bar_chart(event_df, x="event_type", y="count")

st.subheader("Zone Performance")
zone_df = pd.DataFrame(data["zone_performance"])
if not zone_df.empty:
    zone_cols = st.columns(3)
    with zone_cols[0]:
        st.caption("Visits")
        st.bar_chart(zone_df, x="zone_id", y="visits")
    with zone_cols[1]:
        st.caption("Average Dwell Seconds")
        st.bar_chart(zone_df, x="zone_id", y="avg_dwell_seconds")
    with zone_cols[2]:
        st.caption("Billing Conversion Percent")
        st.bar_chart(zone_df, x="zone_id", y="billing_conversion_percent")
    st.dataframe(zone_df, use_container_width=True)
else:
    st.warning("No zone events available yet. Run the zone detector scripts.")

st.subheader("Visitor Sessions")
sessions_df = pd.DataFrame(data["visitor_sessions"])
if not sessions_df.empty:
    visible_columns = [
        "visitor_id",
        "intent_label",
        "intent_score",
        "billing",
        "lost_opportunity",
        "duration_seconds",
        "total_zone_dwell_seconds",
        "billing_queue_seconds",
        "zones",
        "unique_zones",
    ]
    st.dataframe(
        sessions_df[visible_columns],
        use_container_width=True,
        hide_index=True,
    )

st.subheader("POS Context")
pos = data.get("pos_summary", {})
pos_cols = st.columns(2)
pos_cols[0].metric("POS Sales", pos.get("total_sales", 0))
pos_cols[1].metric("POS Orders", pos.get("orders", 0))
brands_df = pd.DataFrame(pos.get("top_brands", []))
if not brands_df.empty:
    st.bar_chart(brands_df, x="brand", y="sales")

with st.expander("Raw Dashboard JSON"):
    st.json(data)
