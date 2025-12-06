# pages/login.py
import streamlit as st
from tinydb import TinyDB, Query
import bcrypt
import os
from ultralytics import YOLO

# --- Setup Database and Hashing ---
# Initialize TinyDB (stores data in 'db.json' in the same directory)
DB_PATH = 'webapp/db/user_db.json'
db = TinyDB(DB_PATH)
User = Query()

def check_password(password, hashed_password):
    """Verify a password against its hash."""
    # bcrypt requires bytes, so we encode the input password
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password)

def login_user(username, password):
    """
    Query the database and verify the password.
    Returns: True/False and the user data (or None).
    """
    user_record = db.search(User.username == username)
    if user_record:
        # User found, now check password
        stored_hash = user_record[0]['password'].encode('latin-1') # Decode string back to bytes
        if check_password(password, stored_hash):
            return True, user_record[0]
    return False, None

st.set_page_config(
    layout="centered"
)
# --- Streamlit Login Page Layout ---
st.title("Login")

if st.session_state.get('logged_in', False):
    st.switch_page("pages/prediction.py")

with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    login_button = st.form_submit_button("Login")

if login_button:
    if not username or not password:
        st.error("Please enter both username and password.")
    else:
        success, user_data = login_user(username, password)
        
        if success:
            st.session_state.logged_in = True
            st.session_state.username = user_data['username']
            st.session_state.full_name = user_data['full_name']
            st.success(f"Login successful! Welcome, {user_data['full_name']}!")
            st.info("Navigating to the main page...")
            st.session_state.ai_model = YOLO('./train/best_yolov8n_15epoch.pt')
            st.switch_page("pages/prediction.py")
        else:
            st.error("Invalid username or password.")

st.markdown("---")
st.write("Don't have an account?")
if st.button("Go to Register"):
    st.switch_page("pages/register.py")