import streamlit as st
import cv2
from ultralytics import YOLO
import pandas as pd
import time
import os
from datetime import datetime

# --- MODULAR IMPORTS ---
from business_engine import (
    get_staff_consultant_advice, 
    get_intent_prediction, 
    calculate_productivity_impact,  # NEW
    get_fairness_score,            # NEW
    run_policy_simulation          # NEW
)
from accessibility_engine import detect_disability_needs
from intent_engine import detect_document_intent

# --- 1. CSS LOADER FUNCTION ---
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    else:
        st.markdown("""
            <style>
            .stApp { background-color: #0f172a; color: #f8fafc; }
            [data-testid="stSidebar"] { background-color: #1e293b !important; }
            .main-header { background-color: #1e293b; border-bottom: 2px solid #38bdf8; padding: 20px; text-align: center; border-radius: 0 0 15px 15px; margin-bottom: 25px; }
            .glass-card { background-color: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 10px; margin-bottom: 15px; }
            [data-testid="stMetricValue"] { color: #38bdf8 !important; }
            .ticket-box { background: white; color: black; padding: 20px; border-radius: 15px; text-align: center; border: 3px dashed #002D62; }
            .simulator-box { background-color: #0f172a; border: 1px solid #38bdf8; padding: 15px; border-radius: 10px; margin-top: 10px; }
            </style>
        """, unsafe_allow_html=True)

st.set_page_config(page_title="CampusSmart Portal", layout="wide", page_icon="🎓")
local_css("assets/style.css")

# --- 2. INITIALIZE SESSION STATE ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'role' not in st.session_state:
    st.session_state.role = ""
if 'current_count' not in st.session_state:
    st.session_state.current_count = 0
if 'queue_data' not in st.session_state: 
    st.session_state.queue_data = []

# --- 3. LOGIN SCREEN ---
if not st.session_state.logged_in:
    st.markdown('<div class="main-header"><h1>🎓 UNIVERSITY STUDENT PORTAL</h1><p>Smart Queue Management System</p></div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,1.5,1])
    with col2:
        with st.container():
            st.subheader("Login to your Account")
            user = st.text_input("Student / Staff ID")
            pw = st.text_input("Password", type="password")
            role = st.selectbox("I am a...", ["Student", "Staff/Admin"])
            if st.button("Sign In"):
                if pw == "password123":
                    st.session_state.logged_in = True
                    st.session_state.role = role
                    st.session_state.username = user
                    st.rerun()
                else:
                    st.error("Access Denied: Incorrect ID or Password")
    st.stop()

# --- 4. NAVIGATION & SIDEBAR ---
st.sidebar.markdown(f"### 👤 {st.session_state.username}")
st.sidebar.info(f"Access Level: {st.session_state.role}")
if st.sidebar.button("Log Out"):
    st.session_state.logged_in = False
    st.rerun()

# --- 5. STAFF/ADMIN DASHBOARD ---
if st.session_state.role == "Staff/Admin":
    st.markdown('<div class="main-header"><h1>🏛️ CAMPUS ADMIN COMMAND CENTER</h1><p>Real-time AI Resource Management</p></div>', unsafe_allow_html=True)
    
    advice_placeholder = st.empty()
    col_cam, col_data = st.columns([2, 1])

    with col_cam:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📸 Live Queue Monitoring")
        img_placeholder = st.empty()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_data:
        # DATA PLACEHOLDERS
        status_placeholder = st.empty() 
        access_placeholder = st.empty() 
        intent_placeholder = st.empty()
        
        # --- NEW: ADMINISTRATIVE DECISION SUPPORT SECTION ---
        st.markdown("### 🏛️ Decision Support")
        impact_placeholder = st.empty()
        fairness_placeholder = st.empty()
        
        st.markdown("---")
        st.subheader("🔮 Policy Simulator")
        add_staff = st.slider("Add Virtual Counters", 0, 5, 0)
        sim_placeholder = st.empty()
        
        table_placeholder = st.empty()  

    # --- VIDEO/AI INITIALIZATION ---
    model = YOLO("yolov8n.pt")
    video_path = "demo_video.mp4" 
    cap = cv2.VideoCapture(video_path if os.path.exists(video_path) else 0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            if os.path.exists(video_path):
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            break
        
        results = model(frame, classes=[0, 24, 73, 63], verbose=False)
        st.session_state.current_count = len([b for b in results[0].boxes if int(b.cls[0]) == 0])
        
        w_count, needs_help = detect_disability_needs(results)
        intents = detect_document_intent(results)
        wait_time = st.session_state.current_count * 5
        advice_data = get_staff_consultant_advice(st.session_state.current_count, wait_time)

        # 1. Update Camera
        img_placeholder.image(results[0].plot(), channels="BGR", use_container_width=True)
        
        # 2. Update Advice & Impact
        with advice_placeholder:
            if needs_help: st.error("🆘 **PRIORITY ASSISTANCE REQUIRED:** Wheelchair detected in lobby.")
            else:
                st.info(f"**{advice_data['msg']}** {advice_data['advice']}")

        # 3. Update Metrics
        with status_placeholder.container():
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            s1, s2 = st.columns(2)
            s1.metric("Live Count", f"{st.session_state.current_count} Ppl")
            s2.metric("Status", "🆘 PRIORITY" if needs_help else ("Busy" if st.session_state.current_count > 5 else "Optimal"))
            st.markdown('</div>', unsafe_allow_html=True)

        # 4. Update Strategic Analytics
        with impact_placeholder:
            hrs_saved = calculate_productivity_impact(len(st.session_state.queue_data))
            st.metric("Academic Hours Saved", f"{hrs_saved} hrs", delta="🚀 Efficiency")

        with fairness_placeholder:
            score = get_fairness_score(0, w_count)
            st.caption(f"⚖️ Queue Fairness Index: {score}%")

        with sim_placeholder:
            sim_wait = run_policy_simulation(add_staff, st.session_state.current_count)
            st.markdown(f"""
            <div class="simulator-box">
                <p style="margin:0; font-size:12px; color:#38bdf8;">PREDICTED WAIT WITH {add_staff + 1} COUNTERS</p>
                <h2 style="margin:0;">{sim_wait} Minutes</h2>
            </div>""", unsafe_allow_html=True)

        # 5. Accessibility/Intent Cards
        with access_placeholder:
            bg = "#450a0a" if needs_help else "#1e293b"
            st.markdown(f'<div style="background:{bg}; padding:10px; border-radius:5px; border:1px solid #7f1d1d; margin-top:5px; color:white;">♿ Wheelchairs: {w_count}</div>', unsafe_allow_html=True)

        with intent_placeholder:
            st.markdown(f'<div style="background:#1e293b; padding:10px; border-radius:5px; border:1px solid #334155; margin-top:5px; color:white;">📁 Files: {intents["folders"]} | 🎒 Bags: {intents["backpacks"]}</div>', unsafe_allow_html=True)
        
        if st.session_state.queue_data:
            with table_placeholder.container():
                st.dataframe(pd.DataFrame(st.session_state.queue_data).tail(3), use_container_width=True)

        time.sleep(0.01)

# --- 6. STUDENT DASHBOARD ---
else:
    st.markdown('<div class="main-header"><h1>📱 STUDENT SMART PASS</h1><p>Skip the line, save your time.</p></div>', unsafe_allow_html=True)
    count = st.session_state.get('current_count', 0)
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.metric("In Queue", f"{count} Students")
        st.markdown('</div>', unsafe_allow_html=True)
    with m2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.metric("Est. Wait", f"{count * 5} min")
        st.markdown('</div>', unsafe_allow_html=True)
    with m3:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.metric("Office Status", "🟢 Optimal" if count < 5 else "🟡 Busy")
        st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1.2])
    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("🎟️ Virtual Ticket")
        with st.form("queue_form", clear_on_submit=True):
            service = st.selectbox("Service Needed", ["Scholarship Inquiry", "ID Card Replacement", "Course Registration", "Fees/Finance"])
            if st.form_submit_button("Join Virtual Queue"):
                ticket_id = f"TICK-{datetime.now().strftime('%M%S')}"
                new_ticket = {"TicketID": ticket_id, "Time": datetime.now().strftime("%H:%M"), "Student": st.session_state.username, "Department": service}
                st.session_state.queue_data.append(new_ticket)
                st.session_state.last_ticket = new_ticket
                st.balloons()
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        if 'last_ticket' in st.session_state:
            t = st.session_state.last_ticket
            st.markdown(f"""
            <div class="ticket-box">
                <h2 style="color:#002D62; margin:0;">DIGITAL PASS</h2>
                <hr>
                <p style="font-size:24px; font-weight:bold;">{t['TicketID']}</p>
                <img src="https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={t['TicketID']}" width="150">
            </div>""", unsafe_allow_html=True)
            