"""Streamlit session state is required because scripts rerun for every interaction."""
import streamlit as st


def initialise_session():
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("user", None)


def login(user):
    st.session_state.authenticated = True
    st.session_state.user = user


def logout():
    st.session_state.authenticated = False
    st.session_state.user = None


def require_login():
    initialise_session()
    if not st.session_state.authenticated:
        st.warning("Please log in on the Home page to continue.")
        st.stop()
