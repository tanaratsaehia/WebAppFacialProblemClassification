# pages/register.py
import streamlit as st
from tinydb import TinyDB, Query
import bcrypt
import os

# --- Setup Database and Hashing ---
DB_PATH = 'webapp/db/user_db.json'
db = TinyDB(DB_PATH)
User = Query()

def hash_password(password):
    """Hash a password using bcrypt."""
    # generate a salt and hash the password
    # gensalt() generates a random salt
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('latin-1')

def register_user(username, full_name, password):
    """
    Check if username exists and register the new user.
    Returns: True on success, False otherwise.
    """
    if db.search(User.username == username):
        return False # Username already exists
    
    hashed_password = hash_password(password)
    
    db.insert({
        'username': username,
        'full_name': full_name,
        'password': hashed_password # Store the hash
    })
    return True

# --- Streamlit Register Page Layout ---
st.title("📝 Register New Account")

if st.session_state.get('logged_in', False):
    st.warning("You are already logged in. Logout first to register a new account.")
    st.stop()

with st.form("register_form"):
    # 1. Username
    username = st.text_input("Username", help="ใช้สำหรับเข้าสู่ระบบ")
    
    # 2. Full Name
    full_name = st.text_input("Full Name", help="ใช้สำหรับแสดงชื่อในการบันทึกข้อมูล/ประวัติ")
    
    # 3. Password
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    
    register_button = st.form_submit_button("Register")

if register_button:
    if not username or not full_name or not password or not confirm_password:
        st.error("Please fill in all required fields.")
    elif password != confirm_password:
        st.error("Passwords do not match!")
    elif len(password) < 6:
        st.error("Password must be at least 6 characters long.")
    else:
        if register_user(username, full_name, password):
            st.success("Registration successful! You can now log in.")
            # Auto-navigate to login page
            st.info("Navigating to the Login page...")
            st.switch_page("pages/login.py")
        else:
            st.error("Registration failed. This username already exists.")

st.markdown("---")
st.write("Already have an account?")
if st.button("Go to Login"):
    st.switch_page("pages/login.py")