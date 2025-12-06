# pages/history.py
import streamlit as st
from tinydb import TinyDB, Query
import base64
from PIL import Image
import io
import pandas as pd

# --- Setup TinyDB for History ---
HISTORY_DB_PATH = 'webapp/db/history_db.json'
history_db = TinyDB(HISTORY_DB_PATH)
History = Query()

# --- Utility Functions ---

def b64_to_img(base64_string):
    """Convert Base64 string back to PIL Image."""
    image_data = base64.b64decode(base64_string)
    return Image.open(io.BytesIO(image_data))

def get_user_history(username):
    """Retrieve all history records for a specific username."""
    return history_db.search(History.username == username)


def navbar():
    """Creates a top-bar navigation menu."""
    if st.session_state.get('logged_in', False):
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            st.button("📅 ประวัติ", use_container_width=True, disabled=True)
        with col2:
            if st.button("✨ ทำนายผล", use_container_width=True):
                st.switch_page("pages/prediction.py")
        with col3:
            if st.button("👤 ข้อมูลผู้ใช้", use_container_width=True):
                st.switch_page("pages/user_info.py")
        st.markdown("---")
    else:
        st.switch_page('pages/login.py')

# --- Streamlit History Page Layout ---
st.set_page_config(
    page_title="History",
    page_icon="",
    layout="centered"
)

if not st.session_state.get('logged_in', False):
    st.switch_page('pages/login.py')
    
navbar()
st.subheader(f"📜 ประวัติการใช้งานของ {st.session_state.full_name}")
# st.markdown("---")

current_username = st.session_state.username
history_records = get_user_history(current_username)

if not history_records:
    st.info("ไม่พบประวัติการทำนายสำหรับผู้ใช้งานนี้")
else:
    # Sort history to show newest first
    history_records.reverse() 
    
    for i, record in enumerate(history_records):
        # st.subheader(f"รายการที่ {len(history_records) - i} ({record['timestamp']})")
        
        
        col_1, col_2 = st.columns([1, 1])
        
        with col_1:
            # Display image
            try:
                image = b64_to_img(record['image_b64'])
                st.image(image, caption="รูปภาพที่ใช้ทำนาย", width='content')
            except Exception as e:
                st.error("ไม่สามารถโหลดรูปภาพได้")
        with col_2:
            st.markdown(f"**รายการที่ {len(history_records) - i}** เมื่อ {record['timestamp']}")
            # st.markdown(f"**วันที่/เวลา:** ")
            st.markdown(f"**ความมั่นใจ:** {record['score']}%")
            st.markdown(f"**ผลการทำนาย:** **{record['predicted_class']}**")
            
        st.markdown("---") # Separator between records