import os
import json
import time
import base64
import threading
from collections import Counter
from datetime import datetime

import requests
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# =========================
# OPTIONAL SOUND (Windows)
# =========================
try:
    import winsound
    SOUND_ENABLED = True
except:
    SOUND_ENABLED = False

def play_sound(file):
    if SOUND_ENABLED and os.path.exists(file):
        winsound.PlaySound(file, winsound.SND_FILENAME)

def play_sound_bg(file):
    threading.Thread(target=play_sound, args=(file,), daemon=True).start()

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="TRINETRA WAR ROOM", layout="wide")

SURICATA_FILE = "eve.json"
COWRIE_FILE = "cowrie.json"
BLOCKED_FILE = "blocked_ips.txt"
SHANKH_FILE = "shankh.wav"
ALARM_FILE = "alarm.wav"
GIF_FILE = "shivaji.gif"

LOGIN_USERNAME = "admin"
LOGIN_PASSWORD = "trinetra"

# =========================
# SESSION
# =========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "alarm_played" not in st.session_state:
    st.session_state.alarm_played = False
if "login_sound_played" not in st.session_state:
    st.session_state.login_sound_played = False

# =========================
# LOGIN BACKGROUND
# =========================
def set_login_background():
    if os.path.exists(GIF_FILE):
        with open(GIF_FILE, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        st.markdown(f"""
        <style>
        .stApp {{
            background:
                linear-gradient(rgba(0,0,0,0.75), rgba(0,0,0,0.45), rgba(0,0,0,0.75)),
                url("data:image/gif;base64,{encoded}") center/cover no-repeat fixed;
        }}
        </style>
        """, unsafe_allow_html=True)

# =========================
# LOGIN SCREEN
# =========================
def login_screen():
    set_login_background()

    st.markdown("""
    <style>
    .login-box {
        background: rgba(0,0,0,0.65);
        padding: 35px;
        border-radius: 20px;
        border: 1px solid #FF6B00;
        box-shadow: 0 0 40px rgba(255,107,0,0.6);
        backdrop-filter: blur(10px);
    }

    .title {
        text-align: center;
        color: #FF6B00;
        font-size: 56px;
        font-weight: bold;
        text-shadow: 0 0 25px rgba(255,107,0,1);
    }

    .subtitle-main {
        display:inline-block;
        background: rgba(0,0,0,0.75);
        color: #FFD166;
        padding: 10px 22px;
        font-size: 20px;
        font-weight: bold;
        border-radius: 10px;
        border: 1px solid #FF6B00;
        box-shadow: 0 0 15px rgba(255,107,0,0.6);
    }

    .subtitle-sub {
        display:inline-block;
        margin-top: 10px;
        background: rgba(0,0,0,0.75);
        color: #ffffff;
        padding: 6px 18px;
        font-size: 14px;
        border-radius: 8px;
        border: 1px solid #FF6B00;
        box-shadow: 0 0 10px rgba(255,107,0,0.4);
        animation: blinkText 1.5s linear infinite;
    }

    @keyframes blinkText {
        50% { opacity: 0.3; }
    }

    .warning {
        text-align:center;
        color:#ff4d4d;
        font-size:13px;
        margin-top:8px;
        letter-spacing:1px;
    }

    .stButton>button {
        background: linear-gradient(90deg, #FF6B00, #FFB347);
        color: black;
        font-weight: bold;
        border-radius: 10px;
        height: 45px;
        box-shadow: 0 0 20px rgba(255,107,0,0.8);
        font-size: 16px;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown("<div class='login-box'>", unsafe_allow_html=True)

        st.markdown("<div class='title'>🔱 TRINETRA</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align:center; margin-top:10px;'>
            <div class='subtitle-main'>AI Cyber Defense Command Center</div><br>
            <div class='subtitle-sub'>Secure Access Terminal • Authorized Personnel Only</div>
            <div class='warning'>⚠ Unauthorized Access is Strictly Prohibited</div>
        </div>
        """, unsafe_allow_html=True)

        if not st.session_state.login_sound_played:
            play_sound_bg(SHANKH_FILE)
            st.session_state.login_sound_played = True

        st.markdown(f"<p style='text-align:center;color:#FFD166;'>System Time: {datetime.now().strftime('%H:%M:%S')}</p>", unsafe_allow_html=True)

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("🔱 ENTER WAR ROOM", use_container_width=True):
            if username == LOGIN_USERNAME and password == LOGIN_PASSWORD:
                play_sound_bg(SHANKH_FILE)
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Access Denied")

        st.markdown("</div>", unsafe_allow_html=True)

# =========================
# SHOW LOGIN
# =========================
if not st.session_state.logged_in:
    login_screen()
    st.stop()

# =========================
# DASHBOARD
# =========================
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at center, #05070d, #000000);
}
h1, h2, h3 {
    color: #FF6B00 !important;
}
</style>
""", unsafe_allow_html=True)

# Load logs
def load_json_logs(file):
    logs = []
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    logs.append(json.loads(line.strip()))
                except:
                    pass
    return logs

suricata_logs = load_json_logs(SURICATA_FILE)
cowrie_logs = load_json_logs(COWRIE_FILE)
blocked_ips = []

if os.path.exists(BLOCKED_FILE):
    with open(BLOCKED_FILE) as f:
        blocked_ips = f.read().splitlines()

suricata_alerts = [x for x in suricata_logs if "alert" in x]

attacker_ips = []
timeline = []

for a in suricata_alerts:
    attacker_ips.append(a.get("src_ip"))
    timeline.append([a.get("timestamp"), a.get("src_ip"), a.get("alert", {}).get("signature"), "Suricata"])

for c in cowrie_logs:
    attacker_ips.append(c.get("src_ip"))
    timeline.append([c.get("timestamp"), c.get("src_ip"), "Cowrie Activity", "Cowrie"])

ip_count = Counter(attacker_ips)
blocked_count = len(blocked_ips)

risk_score = min(int(len(suricata_alerts)*1.5 + len(cowrie_logs)*1.2 + blocked_count*2), 100)

st.sidebar.title("🔱 TRINETRA WAR ROOM")
page = st.sidebar.radio("Navigation", ["War Dashboard", "Live Attack Feed", "Timeline", "Generate Report"])

if page == "War Dashboard":
    st.title("🛡️ WAR COMMAND DASHBOARD")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Suricata Alerts", len(suricata_alerts))
    c2.metric("Cowrie Attacks", len(cowrie_logs))
    c3.metric("Blocked IPs", blocked_count)
    c4.metric("Risk Score", risk_score)

    if risk_score > 70:
        st.error("🚨 WAR MODE ACTIVE")
        if not st.session_state.alarm_played:
            play_sound_bg(ALARM_FILE)
            st.session_state.alarm_played = True

    fig = go.Figure(go.Indicator(mode="gauge+number", value=risk_score, gauge={'axis': {'range': [0, 100]}}))
    st.plotly_chart(fig, use_container_width=True)

elif page == "Live Attack Feed":
    st.title("🔴 Live Attack Feed")
    if timeline:
        df = pd.DataFrame(timeline, columns=["Time","IP","Attack","Source"])
        st.dataframe(df.tail(20))

elif page == "Timeline":
    st.title("Attack Timeline")
    df = pd.DataFrame(timeline, columns=["Time","IP","Attack","Source"])
    st.dataframe(df)

elif page == "Generate Report":
    if st.button("Generate PDF Report"):
        styles = getSampleStyleSheet()
        pdf_file = "TRINETRA_Report.pdf"
        doc = SimpleDocTemplate(pdf_file)
        content = []
        content.append(Paragraph("TRINETRA Cyber Defense Report", styles["Title"]))
        content.append(Paragraph(f"Risk Score: {risk_score}", styles["Normal"]))
        doc.build(content)
        with open(pdf_file, "rb") as f:
            st.download_button("Download Report", f, file_name=pdf_file)

st.caption(f"Last Updated: {datetime.now().strftime('%H:%M:%S')}")
time.sleep(5)
st.rerun()