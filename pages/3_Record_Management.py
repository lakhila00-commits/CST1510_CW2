import streamlit as st
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.records import UserRecordService
from app_model.ui import apply_theme, hero

st.set_page_config(page_title="My Records | UK Road Safety Intelligence Hub", layout="wide")
require_login()
apply_theme()
hero("My road-safety records", "Keep private observations and actions linked to your account.")
service = UserRecordService(DatabaseManager())
user_id = st.session_state.user["id"]
st.markdown("### Add a new observation")
with st.form("new_record", clear_on_submit=True, border=True):
    first, second = st.columns(2)
    with first: title = st.text_input("Title", placeholder="e.g. Lighting concern")
    with second: location = st.text_input("Location", placeholder="e.g. Junction name or road")
    description = st.text_area("Description", placeholder="Describe the issue, pattern, or follow-up action.")
    severity = st.selectbox("Priority", sorted(service.ALLOWED_SEVERITIES))
    if st.form_submit_button("Save record"):
        try:
            service.create(user_id, title, location, description, severity); st.success("Record saved.")
        except ValueError as error: st.error(str(error))
st.markdown("### Saved observations")
records = service.list_for_user(user_id)
if not records:
    st.info("You have not created any records yet.")
for record in records:
    with st.expander(f"{record['title']} - {record['severity']}"):
        st.write(f"**Location:** {record['location']}")
        st.write(record["description"])
        with st.form(f"edit_{record['id']}"):
            title = st.text_input("Title", record["title"])
            location = st.text_input("Location", record["location"])
            description = st.text_area("Description", record["description"])
            severity = st.selectbox("Priority", sorted(service.ALLOWED_SEVERITIES), index=sorted(service.ALLOWED_SEVERITIES).index(record["severity"]))
            if st.form_submit_button("Update"):
                service.update(record["id"], user_id, title, location, description, severity); st.success("Record updated."); st.rerun()
        confirm = st.checkbox("I confirm deletion", key=f"confirm_{record['id']}")
        if st.button("Delete", key=f"delete_{record['id']}", disabled=not confirm):
            service.delete(record["id"], user_id); st.success("Record deleted."); st.rerun()
