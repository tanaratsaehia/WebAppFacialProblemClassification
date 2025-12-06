import streamlit as st
import os

os.makedirs('webapp/db', exist_ok=True)

st.session_state.logged_in = False
st.session_state.username = None
st.session_state.ai_model = None

st.set_page_config(
    layout="centered",
    initial_sidebar_state="collapsed"
)
st.switch_page("pages/login.py")