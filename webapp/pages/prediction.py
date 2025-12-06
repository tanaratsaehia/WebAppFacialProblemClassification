import streamlit as st
from PIL import Image
import numpy as np
from ultralytics import YOLO
from tinydb import TinyDB, Query
import base64
import io
from datetime import datetime

HISTORY_DB_PATH = 'webapp/db/history_db.json'
history_db = TinyDB(HISTORY_DB_PATH)
History = Query() 

CLASS_NAMES = ["สิว", "สิวข้าวสาร", "โรซาเซีย (สิวหน้าแดง)", "ผิวหนังอักเสบรอบปาก"]
# {0: 'Acne', 1: 'Milia', 2: 'Rosacea', 3: 'dermatitis perioral'}
CLASS_DESCRIPTIONS = {
    "สิว": {
        "thai_name": "สิว",
        "description": "ความผิดปกติของต่อมไขมันและรูขุมขนที่มักเกิดจากการอุดตันของน้ำมันและเซลล์ผิวหนังตาย",
        "symptoms": "สิวอักเสบ, สิวอุดตัน (หัวดำ/หัวขาว), ตุ่มแดง, ตุ่มหนอง และอาจเกิดรอยแผลเป็นได้",
        "treatment": "1. **ทำความสะอาดผิว:** ล้างหน้าด้วยผลิตภัณฑ์ที่อ่อนโยน วันละ 2 ครั้ง \n\n 2. **ใช้ยาแต้ม:** ใช้ผลิตภัณฑ์ที่มีส่วนผสมของ Benzoyl Peroxide หรือ Salicylic Acid \n\n 3. **ห้ามแกะ/บีบ:** การบีบสิวอาจทำให้อักเสบหนักขึ้นและเกิดรอยดำ/แผลเป็น \n\n 4. **ปรึกษาผู้เชี่ยวชาญ:** หากสิวรุนแรง ควรปรึกษาแพทย์ผิวหนังเพื่อรับยาทาหรือยารับประทานที่เหมาะสม"
    },
    "สิวข้าวสาร": {
        "thai_name": "สิวข้าวสาร",
        "description": "ถุงซีสต์ขนาดเล็กที่บรรจุเคราติน (โปรตีน) อยู่ใต้ผิวหนัง มักไม่ก่อให้เกิดการอักเสบ",
        "symptoms": "ตุ่มสีขาวหรือสีเหลืองอ่อนขนาดเล็กและแข็ง มีขอบเขตชัดเจน มักพบบริเวณรอบดวงตา แก้ม และหน้าผาก",
        "treatment": "1. **ไม่ต้องทำอะไร:** สิวข้าวสารมักไม่เป็นอันตรายและสามารถหายไปได้เอง โดยเฉพาะในทารก \n\n 2. **หลีกเลี่ยงการขัดถู:** การขัดผิวที่รุนแรงอาจทำให้ผิวระคายเคือง \n\n 3. **ปรึกษาแพทย์:** หากต้องการกำจัดออก ควรให้แพทย์หรือผู้เชี่ยวชาญใช้เข็มปลอดเชื้อสะกิดหรือใช้เครื่องมือทางการแพทย์เท่านั้น **ห้ามพยายามบีบออกด้วยตัวเอง**"
    },
    "โรซาเซีย (สิวหน้าแดง)": {
        "thai_name": "โรซาเซีย (สิวหน้าแดง)",
        "description": "ภาวะผิวหนังอักเสบเรื้อรังที่ส่งผลให้เกิดความผิดปกติของหลอดเลือดและต่อมไขมันบนใบหน้า",
        "symptoms": "ผิวหน้าแดงง่ายและถาวร, มองเห็นเส้นเลือดฝอยชัดเจน, มีอาการแสบร้อน, บางครั้งมีตุ่มแดงหรือตุ่มหนองคล้ายสิว",
        "treatment": "1. **หลีกเลี่ยงปัจจัยกระตุ้น:** งดเครื่องดื่มแอลกอฮอล์, อาหารรสเผ็ดจัด, อุณหภูมิร้อนจัด/เย็นจัด, และแสงแดด \n\n 2. **ใช้ครีมกันแดด:** ทาครีมกันแดดที่มี SPF 30 ขึ้นไปทุกวัน \n\n 3. **ใช้ผลิตภัณฑ์อ่อนโยน:** เลี่ยงผลิตภัณฑ์ที่มีส่วนผสมของแอลกอฮอล์หรือน้ำหอม \n\n 4. **พบแพทย์:** ควรพบแพทย์เพื่อรับการรักษาด้วยยาทา (เช่น Metronidazole) หรือยารับประทาน"
    },
    "ผิวหนังอักเสบรอบปาก": {
        "thai_name": "ผิวหนังอักเสบรอบปาก",
        "description": "ผื่นอักเสบที่มักเกิดขึ้นรอบปาก อาจเกิดจากการใช้ผลิตภัณฑ์ที่มีสเตียรอยด์บนใบหน้าเป็นเวลานาน",
        "symptoms": "ผื่นแดง, ตุ่มแดงเล็กๆ หรือตุ่มหนองเล็กๆ กระจุกตัวรอบปากและคาง โดยมักมีพื้นที่ว่างเล็กน้อยระหว่างขอบปากกับผื่น อาจมีอาการคันหรือแสบร้อน",
        "treatment": "1. **หยุดใช้สเตียรอยด์:** หากกำลังใช้ยาทาที่มีสเตียรอยด์ที่หน้าอยู่ ให้ปรึกษาแพทย์เพื่อหยุดใช้ทันที \n\n 2. **ใช้ผลิตภัณฑ์ที่เหมาะสม:** ทำความสะอาดผิวอย่างอ่อนโยน และหยุดใช้เครื่องสำอางหรือครีมบำรุงที่อาจระคายเคือง \n\n 3. **ปรึกษาแพทย์:** แพทย์มักสั่งยาปฏิชีวนะชนิดทา (เช่น Erythromycin, Metronidazole) หรือชนิดรับประทานเพื่อควบคุมอาการอักเสบ"
    }
}

@st.cache_data
def load_yolo_model():
    if not st.session_state.logged_in:
        st.switch_page('pages/login.py')
    else:
        return st.session_state.ai_model

def predict_image_class(model, image_data):
    results = model(image_data)
    probabilities = results[0].probs.data.numpy().flatten()
    most_prob_index = np.argmax(probabilities)
    
    return probabilities, most_prob_index

def img_to_base64(img):
    """Convert PIL Image to Base64 string for TinyDB storage."""
    buffered = io.BytesIO()
    # Save the image in JPEG format to the buffer
    img.save(buffered, format="JPEG") 
    # Encode the buffer content to base64
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

def save_history(username, image, predicted_class, score):
    """Save prediction history to TinyDB."""
    now = datetime.now()
    history_db.insert({
        'username': username,
        'timestamp': now.strftime("%d/%m/%Y %H:%M"), # dd/mm/YYYY hh:mm
        'image_b64': img_to_base64(image),
        'predicted_class': predicted_class,
        'score': f"{score:.2f}"
    })

def navbar():
    """Creates a top-bar navigation menu."""
    if st.session_state.get('logged_in', False):
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("📅 ประวัติ", use_container_width=True):
                st.switch_page("pages/history.py")
                
        with col2:
            st.button("✨ ทำนายผล", use_container_width=True, disabled=True)
        with col3:
            if st.button("👤 ข้อมูลผู้ใช้", use_container_width=True):
                st.switch_page("pages/user_info.py")
        st.markdown("---")
    else:
        st.switch_page('pages/login.py')

# --- Streamlit Application Layout ---
def main():
    navbar()
    st.title("✨ AI คัดแยกปัญหาบนใบหน้า")
    
    # User selects single image file
    uploaded_file = st.file_uploader(
        "Choose an image file...", 
        type=["jpg", "jpeg", "png"]
    )

    # State for handling the submit button
    if 'submitted' not in st.session_state:
        st.session_state.submitted = False

    yolo_model = load_yolo_model()

    if uploaded_file is not None:
        # Show selected image file
        image = Image.open(uploaded_file)
        _, cent_co,_ = st.columns(3)
        with cent_co:
            st.image(image)

        # Confirm with submit button
        if st.button("ทำนายผล", width='stretch'):
            st.session_state.submitted = True
        
        # Compute prediction with yolo model and 5. Display results
        if st.session_state.submitted:
            st.markdown("---")
            
            # Get prediction
            with st.spinner('กำลังประมวลผล...'):
                probabilities, most_prob_index = predict_image_class(yolo_model, image)
            
            # Most probable class name and probability
            most_prob_class = CLASS_NAMES[most_prob_index]
            most_prob_score = probabilities[most_prob_index] * 100
            save_history(st.session_state.username, image, most_prob_class, most_prob_score)

            st.header(f"ผลการทำนาย {most_prob_class}")
            st.write(f"ทำนายด้วยความมั่นใจ {most_prob_score:.2f}%")
            details = CLASS_DESCRIPTIONS.get(most_prob_class, None)
            
            if details:
                st.subheader("ลักษณะอาการ")
                st.markdown(f"*{details['description']}* \n\n ซึ่งมักมีอาการ {details['symptoms']}")

                st.subheader("การดูแลเบื้องต้น (เมื่อเกิดขึ้นบนใบหน้า)")
                st.markdown(details['treatment'])
            else:
                st.error("ไม่พบข้อมูลรายละเอียดสำหรับคลาสนี้")
    else:
        # Reset submission state if no file is uploaded
        st.session_state.submitted = False
        
if __name__ == "__main__":
    st.set_page_config(
        layout="centered"
    )
    main()