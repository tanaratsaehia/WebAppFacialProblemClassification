# pages/user_info.py
import streamlit as st
from tinydb import TinyDB, Query
import bcrypt
import os

USER_DB_PATH = 'webapp/db/user_db.json'
user_db = TinyDB(USER_DB_PATH)
User = Query()

# --- Utility Functions ---

def hash_password(password):
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('latin-1')

def update_user_password(username, new_password):
    """Update the password hash for the current user."""
    hashed_password = hash_password(new_password)
    # Update the user record with the new hash
    user_db.update(
        {'password': hashed_password}, 
        User.username == username
    )
    return True

def logout():
    """Clear session state and redirect to login page."""
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.full_name = None
    st.switch_page('pages/login.py')

# --- Navigation Top Bar (Reused from prediction.py) ---

def navbar():
    """Creates a top-bar navigation menu."""
    if st.session_state.get('logged_in', False):
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("📅 ประวัติ", use_container_width=True):
                st.switch_page("pages/history.py")
                
        with col2:
            if st.button("✨ ทำนายผล", use_container_width=True):
                st.switch_page("pages/prediction.py")
        with col3:
            if st.button("👤 ข้อมูลผู้ใช้", use_container_width=True, disabled=True):
                st.switch_page("pages/user_info.py")
        st.markdown("---")
    else:
        st.switch_page('pages/login.py')

# --- Streamlit User Info Page Layout ---

st.set_page_config(
    # page_title="User Info",
    # page_icon="👤",
    layout="centered"
)

if not st.session_state.get('logged_in', False):
    st.switch_page('pages/login.py')
    
navbar()

# --- Display User Information ---
st.subheader("👤 ข้อมูลบัญชี")
st.write(f"**ชื่อผู้ใช้ (Username):** {st.session_state.username}")
st.write(f"**ชื่อเต็ม (Full Name):** {st.session_state.full_name}")

st.markdown("---")

# --- Change Password Section ---
st.subheader("🔑 เปลี่ยนรหัสผ่าน")

with st.form("change_password_form"):
    new_password = st.text_input("รหัสผ่านใหม่", type="password")
    confirm_password = st.text_input("ยืนยันรหัสผ่านใหม่", type="password")
    
    change_button = st.form_submit_button("เปลี่ยนรหัสผ่าน")

if change_button:
    if not new_password or not confirm_password:
        st.error("กรุณากรอกรหัสผ่านทั้งสองช่อง")
    elif new_password != confirm_password:
        st.error("รหัสผ่านไม่ตรงกัน!")
    elif len(new_password) < 6:
        st.error("รหัสผ่านต้องมีความยาวอย่างน้อย 6 ตัวอักษร")
    else:
        if update_user_password(st.session_state.username, new_password):
            st.success("เปลี่ยนรหัสผ่านสำเร็จ!")
        else:
            st.error("เกิดข้อผิดพลาดในการเปลี่ยนรหัสผ่าน กรุณาลองใหม่อีกครั้ง")

st.markdown("---")

# --- Logout Button ---
if st.button("🚪 ออกจากระบบ (Logout)", type="primary"):
    logout()