import streamlit as st
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions

st.set_page_config(page_title="Collision Data | UK Road Safety Intelligence Hub", layout="wide")
require_login()
st.title("Collision data explorer")
data = read_collisions(DatabaseManager())
if data.empty:
    st.warning("No collision data has been imported yet."); st.stop()
term = st.text_input("Search collision ID or local authority")
if term:
    mask = data.collision_id.str.contains(term, case=False, na=False) | data.local_authority.str.contains(term, case=False, na=False)
    data = data[mask]
if data.empty:
    st.info("No collisions matched your search."); st.stop()
limit = st.selectbox("Rows to display", [25, 50, 100, 250], index=1)
labels = data.rename(columns={"collision_id":"Collision ID", "collision_date":"Date", "collision_time":"Time", "speed_limit":"Speed limit", "local_authority":"Local authority"})
st.dataframe(labels.head(limit), use_container_width=True, hide_index=True)
st.download_button("Download filtered CSV", data.to_csv(index=False).encode("utf-8"), "filtered_collisions.csv", "text/csv")
