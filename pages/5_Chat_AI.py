import os
import streamlit as st
from app_model.session import require_login
from app_model.db import DatabaseManager
from app_model.data_access import read_collisions
from app_model.analytics import CollisionAnalytics
from app_model.ai_assistant import RoadSafetyAssistant
from app_model.ui import apply_theme, hero

st.set_page_config(page_title="AI Assistant | UK Road Safety Intelligence Hub", layout="wide")
require_login()
apply_theme()
hero("Ask about the data", "Get an AI-generated explanation grounded in the verified figures below.")
st.caption("AI explanations are distinct from verified data. The assistant does not receive passwords or private records.")
data = read_collisions(DatabaseManager())
stats = CollisionAnalytics.kpis(data)
summary_columns = st.columns(3)
summary_columns[0].metric("Reported collisions", f"{stats['total_collisions']:,}")
summary_columns[1].metric("Total casualties", f"{stats['total_casualties']:,}")
summary_columns[2].metric("Fatal collisions", f"{stats['fatal_collisions']:,}")
question = st.chat_input("Ask about the available collision data")
if question:
    if data.empty:
        st.warning("There is no collision data to analyse yet. Initialise the dataset first.")
        st.stop()
    try:
        api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))
        model = st.secrets.get("OPENAI_MODEL", "gpt-4o-mini")
    except Exception:
        api_key, model = os.getenv("OPENAI_API_KEY"), "gpt-4o-mini"
    assistant = RoadSafetyAssistant(api_key=api_key, model=model)
    with st.chat_message("user"): st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("Preparing a grounded answer..."):
            success, response = assistant.answer(question, CollisionAnalytics.verified_context(data))
        (st.write if success else st.warning)(response)
