"""Home page and secure account entry point."""
import streamlit as st
from app_model.db import DatabaseManager
from app_model.schema import initialise_schema
from app_model.users import AuthService
from app_model.session import initialise_session, login, logout
from app_model.ui import apply_theme, hero
from app_model.initialization import ensure_collision_data

st.set_page_config(page_title="UK Road Safety Intelligence Hub", page_icon="🛣️", layout="wide")
manager = DatabaseManager()
with manager.connect() as connection:
    initialise_schema(connection)
auth = AuthService(manager)
initialise_session()
apply_theme()

@st.cache_data(show_spinner=False)
def initialise_data_once():
    return ensure_collision_data(manager)

with st.spinner("Checking the official collision dataset..."):
    data_ready, data_message = initialise_data_once()
if not data_ready:
    st.error(data_message)
else:
    st.caption(data_message)

hero("Road safety, made clear.", "Explore official collision patterns across Great Britain with confidence.")
st.info("Data scope: police-reported personal-injury collisions in Great Britain. Counts describe recorded collisions, not road-user risk.")

if st.session_state.authenticated:
    st.success(f"Welcome back, {st.session_state.user['username']}.")
    left, right = st.columns([1, 4])
    with left:
        if st.button("Log out"):
            logout()
            st.rerun()
    with right:
        st.page_link("pages/1_Dashboard.py", label="Open dashboard", icon="📊")
else:
    st.markdown("### Your secure workspace")
    st.caption("Sign in to explore the data or create an account to begin.")
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            success, message, user = auth.authenticate(username, password)
            if success:
                login(user)
                st.success(message)
                st.rerun()
            st.error(message)
    with register_tab:
        with st.form("register_form"):
            username = st.text_input("Choose a username")
            password = st.text_input("Choose a password", type="password")
            confirmation = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account")
        if submitted:
            success, message = auth.register(username, password, confirmation)
            (st.success if success else st.error)(message)
