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
points = points[points.severity.isin(severity)].head(10_000)
st.info(f"Showing up to 10,000 valid Great Britain coordinates. Your current selection contains {len(points):,} points.")
st.map(points.rename(columns={"latitude":"lat", "longitude":"lon"})[["lat", "lon"]])
st.dataframe(points[["collision_id", "collision_date", "severity", "local_authority", "latitude", "longitude"]].head(100), hide_index=True, use_container_width=True)
