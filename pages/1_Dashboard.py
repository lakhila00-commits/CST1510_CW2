import streamlit as st
import pandas as pd
from app_model.session import require_login, logout
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions
from app_model.analytics import CollisionAnalytics
from app_model.ui import apply_theme, hero, metric_card, sidebar_identity

st.set_page_config(page_title="Dashboard | UK Road Safety Intelligence Hub", layout="wide")
require_login()
apply_theme()
sidebar_identity()
if st.sidebar.button("Log out"):
    logout(); st.switch_page("main.py")
hero("Road safety overview", "Use the filters to focus every metric and chart on the same slice of data.")
try:
    data = read_collisions(DatabaseManager())
except Exception as error:
    st.error(f"Data is not ready: {error}")
    st.stop()
if data.empty:
    st.warning("No imported collision data yet. Run `python fetch_data.py` then `python load_data.py`.")
    st.stop()
dates = pd.to_datetime(data["collision_date"])
with st.sidebar:
    st.markdown("### Explore the data")
    st.caption("Filters apply to all dashboard results.")
    date_range = st.date_input("Collision dates", value=(dates.min().date(), dates.max().date()), min_value=dates.min().date(), max_value=dates.max().date())
    severity = st.multiselect("Severity", sorted(data.severity.unique()), default=sorted(data.severity.unique()))
    speed_options = [*sorted(data.speed_limit.dropna().unique()), "Not recorded"]
    speed = st.multiselect("Speed limit", speed_options, default=speed_options)
    weather = st.multiselect("Weather", sorted(data.weather.unique()), default=sorted(data.weather.unique()))
    surface = st.multiselect("Road surface", sorted(data.road_surface.unique()), default=sorted(data.road_surface.unique()))
    light = st.multiselect("Light conditions", sorted(data.light_conditions.unique()), default=sorted(data.light_conditions.unique()))
    area = st.multiselect("Area", sorted(data.urban_rural.unique()), default=sorted(data.urban_rural.unique()))
if len(date_range) != 2:
    st.warning("Choose a start and end date."); st.stop()
filtered = CollisionAnalytics.filter_data(data, *date_range, severity, speed, weather, surface, light, area)
if filtered.empty:
    st.warning("No collisions match this filter combination. Adjust or clear one or more filters to continue.")
    st.stop()
kpis = CollisionAnalytics.kpis(filtered)
columns = st.columns(5, gap="medium")
for column, (label, value) in zip(columns, [("Reported collisions", kpis["total_collisions"]), ("Casualties", kpis["total_casualties"]), ("Fatal collisions", kpis["fatal_collisions"]), ("Serious collisions", kpis["serious_collisions"]), ("Avg casualties/collision", kpis["average_casualties"])]):
    metric_card(column, label, f"{value:,}" if isinstance(value, int) else value)
st.caption("Fatal collisions are collision events, not the number of people killed. All counts are filtered results.")
left, right = st.columns(2)
with left:
    st.subheader("Monthly collision trend")
    trend = CollisionAnalytics.monthly_trend(filtered).set_index("month")
    st.line_chart(trend)
    st.subheader("Collisions by speed limit")
    st.bar_chart(filtered.groupby("speed_limit").size())
with right:
    st.subheader("Severity distribution")
    st.bar_chart(filtered["severity"].value_counts())
    st.subheader("Weather conditions")
    st.bar_chart(filtered["weather"].value_counts())
st.subheader("Collisions by hour")
hours = pd.to_datetime(filtered.collision_time, format="%H:%M", errors="coerce").dt.hour
st.bar_chart(hours.value_counts().sort_index())
st.subheader("Urban and rural collisions")
st.bar_chart(filtered["urban_rural"].value_counts())
