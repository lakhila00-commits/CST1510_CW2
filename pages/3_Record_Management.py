import streamlit as st
from datetime import date
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions
from app_model.records import UserRecordService, UserCollisionService
from app_model.models import CollisionRecord

st.set_page_config(page_title="My Records | UK Road Safety Intelligence Hub", layout="wide")
require_login()
st.title("My road-safety records")
st.caption("Keep private observations and editable collision working copies.")
service = UserRecordService(DatabaseManager())
collision_service = UserCollisionService(DatabaseManager())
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
            service.create(user_id, title, location, description, severity)
            st.success("Record saved.")
        except ValueError as error:
            st.error(str(error))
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
                try:
                    if service.update(record["id"], user_id, title, location, description, severity):
                        st.success("Record updated.")
                        st.rerun()
                    else:
                        st.error("Record could not be updated. It may no longer belong to you.")
                except ValueError as error:
                    st.error(str(error))
        confirm = st.checkbox("I confirm deletion", key=f"confirm_{record['id']}")
        if st.button("Delete", key=f"delete_{record['id']}", disabled=not confirm):
            if service.delete(record["id"], user_id):
                st.success("Record deleted.")
                st.rerun()
            else:
                st.error("Record could not be deleted.")

st.divider()
st.markdown("### Editable collision working copies")
st.caption("These are private user-owned working copies. Official DfT records in the dashboard remain read-only.")
official_data = read_collisions(DatabaseManager())
search_id = st.text_input("Find an official collision ID to copy", placeholder="Enter all or part of a collision ID")
if search_id:
    matches = official_data[official_data["collision_id"].str.contains(search_id, case=False, regex=False, na=False)].head(50)
    if matches.empty:
        st.info("No official collisions matched that ID.")
    else:
        selected_id = st.selectbox("Select official collision", matches["collision_id"].tolist())
        selected = matches.loc[matches["collision_id"] == selected_id].iloc[0]
        if st.button("Create private working copy from selected collision"):
            copied = CollisionRecord(
                selected["collision_id"], selected["collision_date"], selected["collision_time"],
                selected["severity"], selected["vehicles"], selected["casualties"],
                selected["speed_limit"], selected["weather"], selected["road_surface"],
                selected["light_conditions"], selected["latitude"], selected["longitude"],
                selected["urban_rural"], selected["local_authority"],
            )
            try:
                collision_service.create(user_id, copied)
                st.success("Private working copy created. The official record is unchanged.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))
            except Exception:
                st.error("A working copy with this collision ID already exists in your account.")

st.caption("Or create a new working copy manually.")
with st.form("collision_working_copy", clear_on_submit=True, border=True):
    one, two, three = st.columns(3)
    with one: collision_id = st.text_input("Working-copy collision ID")
    with two: collision_date = st.date_input("Collision date")
    with three: collision_severity = st.selectbox("Collision severity", ["Slight", "Serious", "Fatal"])
    one, two, three = st.columns(3)
    with one: vehicles = st.number_input("Vehicles", min_value=0, value=0)
    with two: casualties = st.number_input("Casualties", min_value=0, value=0)
    with three: speed_limit = st.number_input("Speed limit", min_value=0, value=30)
    if st.form_submit_button("Create working copy"):
        record = CollisionRecord(
            collision_id.strip(), str(collision_date), None, collision_severity,
            int(vehicles), int(casualties), int(speed_limit), "Not recorded",
            "Not recorded", "Not recorded", None, None, "Not recorded", "Not recorded",
        )
        try:
            collision_service.create(user_id, record)
            st.success("Working copy created.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

for record in collision_service.list_for_user(user_id):
    with st.expander(f"Working copy: {record['collision_id']} ({record['severity']})"):
        st.write(f"Date: {record['collision_date']} · Vehicles: {record['vehicles']} · Casualties: {record['casualties']}")
        with st.form(f"update_collision_{record['id']}"):
            updated_id = st.text_input("Collision ID", record["collision_id"])
            updated_date = st.date_input("Collision date", value=date.fromisoformat(record["collision_date"]))
            updated_severity = st.selectbox("Severity", ["Slight", "Serious", "Fatal"], index=["Slight", "Serious", "Fatal"].index(record["severity"]))
            if st.form_submit_button("Update working copy"):
                updated = CollisionRecord(
                    updated_id.strip(), str(updated_date), record["collision_time"], updated_severity,
                    record["vehicles"], record["casualties"], record["speed_limit"],
                    record["weather"], record["road_surface"], record["light_conditions"],
                    record["latitude"], record["longitude"], record["urban_rural"], record["local_authority"],
                )
                try:
                    if collision_service.update(record["id"], user_id, updated):
                        st.success("Working copy updated.")
                        st.rerun()
                    else:
                        st.error("Working copy could not be updated.")
                except ValueError as error:
                    st.error(str(error))
        confirm_collision = st.checkbox("I confirm deletion", key=f"confirm_collision_{record['id']}")
        if st.button("Delete working copy", key=f"delete_collision_{record['id']}", disabled=not confirm_collision):
            if collision_service.delete(record["id"], user_id):
                st.success("Working copy deleted.")
                st.rerun()
            else:
                st.error("Working copy could not be deleted.")
