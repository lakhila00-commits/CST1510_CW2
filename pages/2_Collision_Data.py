import streamlit as st
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions
from app_model.ui import apply_theme, hero

st.set_page_config(page_title="Collision Data | UK Road Safety Intelligence Hub", layout="wide")
require_login()
apply_theme()
hero("Collision data explorer", "Search the imported collision dataset, inspect a manageable view, or download your results.")
data = read_collisions(DatabaseManager())
if data.empty:
    st.warning("No collision data has been imported yet."); st.stop()
search_col, limit_col = st.columns([3, 1])
with search_col:
    term = st.text_input("Search collision ID or local authority", placeholder="e.g. 2025 or a local authority name")
with limit_col:
    limit = st.selectbox("Rows to display", [25, 50, 100, 250], index=1)
if term:
    # Literal matching keeps characters such as [] and * safe and predictable.
    mask = data.collision_id.str.contains(term, case=False, na=False, regex=False) | data.local_authority.str.contains(term, case=False, na=False, regex=False)
    data = data[mask]
if data.empty:
    st.info("No collisions matched your search."); st.stop()
labels = data.rename(columns={"collision_id":"Collision ID", "collision_date":"Date", "collision_time":"Time", "speed_limit":"Speed limit", "local_authority":"Local authority"})
page_count = max(1, (len(labels) - 1) // limit + 1)
page = st.number_input("Page", min_value=1, max_value=page_count, value=1, step=1)
start = (page - 1) * limit
st.caption(f"Showing {start + 1:,}–{min(start + limit, len(labels)):,} of {len(labels):,} matching records.")
st.dataframe(labels.iloc[start:start + limit], use_container_width=True, hide_index=True)
st.download_button("Download current results as CSV", data.to_csv(index=False).encode("utf-8"), "filtered_collisions.csv", "text/csv", type="primary")
