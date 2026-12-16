import streamlit as st
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions
from app_model.ui import apply_theme, hero

st.set_page_config(page_title="Map | UK Road Safety Intelligence Hub", layout="wide")
require_login()
apply_theme()
hero("Geographical analysis", "Explore the location of recorded collisions across Great Britain.")
data = read_collisions(DatabaseManager())
points = data.dropna(subset=["latitude", "longitude"]).copy()
points = points[points.latitude.between(49, 61) & points.longitude.between(-9, 3)]
if points.empty:
    st.warning("There are no valid mappable coordinates."); st.stop()
severity = st.multiselect("Severity", sorted(points.severity.unique()), default=sorted(points.severity.unique()))
points = points[points.severity.isin(severity)]
if points.empty:
    st.warning("No mappable records match the selected severity. Select one or more severities.")
    st.stop()
total_points = len(points)
if total_points > 10_000:
    points = points.sample(n=10_000, random_state=1510)
    st.info(f"Showing a reproducible 10,000-point sample from {total_points:,} valid selected locations.")
else:
    st.info(f"Showing all {total_points:,} valid selected locations.")
st.caption("Map points represent collision locations; colours are not severity coded in this lightweight map view. Use the severity filter to compare groups.")
st.map(points.rename(columns={"latitude":"lat", "longitude":"lon"})[["lat", "lon"]])
st.dataframe(points[["collision_id", "collision_date", "severity", "local_authority", "latitude", "longitude"]].head(100), hide_index=True, use_container_width=True)
