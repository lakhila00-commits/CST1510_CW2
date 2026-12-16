"""Home page and secure account entry point."""
import streamlit as st
from app_model.db import DatabaseManager
from app_model.schema import initialise_schema
from app_model.users import AuthService
from app_model.session import initialise_session, login, logout

st.set_page_config(page_title="UK Road Safety Intelligence Hub", page_icon="🛣️", layout="wide")
manager = DatabaseManager()
with manager.connect() as connection:
    initialise_schema(connection)
auth = AuthService(manager)
initialise_session()

st.title("UK Road Safety Intelligence Hub")
st.caption("Explore Department for Transport STATS19 personal-injury collision data for Great Britain.")
st.info("Coverage is Great Britain, not the whole United Kingdom. Counts show recorded collisions, not risk: traffic exposure is not included.")

if st.session_state.authenticated:
    st.success(f"Signed in as {st.session_state.user['username']}.")
    if st.button("Log out"):
        logout()
        st.rerun()
    st.page_link("pages/1_Dashboard.py", label="Open the dashboard", icon="📊")
else:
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
