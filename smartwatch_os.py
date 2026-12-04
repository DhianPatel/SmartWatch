from datetime import datetime
from zoneinfo import ZoneInfo
import math
import random
import sqlite3
import time
import urllib.parse
import cv2
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="M.I.C.H.A.E.L. Watch OS | Dhian Patel", page_icon="🤖", layout="centered")

# --- M.I.C.H.A.E.L. HUD & CODING MATRIX WALLPAPER ---
st.markdown("""
<style>
.stApp {
    background-color: #030712;
    background-image: 
        radial-gradient(rgba(0, 240, 255, 0.14) 1px, transparent 1px),
        linear-gradient(135deg, #030712 0%, #091526 50%, #020617 100%);
    background-size: 20px 20px, 100% 100%;
    color: #e0f2fe;
}
.block-container {
    max-width: 500px;
    padding-top: 1.4rem;
    padding-bottom: 2rem;
    background: rgba(8, 18, 32, 0.90);
    border: 2px solid #00f0ff;
    border-radius: 28px;
    box-shadow: 0 0 28px rgba(0, 240, 255, 0.25);
}
.michael-banner {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(0, 240, 255, 0.08);
    padding: 10px 14px;
    border-radius: 14px;
    border-left: 4px solid #00f0ff;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# --- CUSTOM SVG LOGOS FOR EVERY APP & GAME ---
APP_LOGOS = {
    "M.I.C.H.A.E.L. Command": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#00f0ff" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3"/></svg>',
    "Auto Fitness & Vitals": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#00ff88" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "Clock, Alarm & World": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fbbf24" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "M.I.C.H.A.E.L. Search Engine": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "SmartBanking Portal": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#60a5fa" stroke-width="2"><path d="M3 21h18M3 10h18M5 6l7-3 7 3M4 10v11M20 10v11M8 14v3M12 14v3M16 14v3"/></svg>',
    "Arcade Games Hub": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#f472b6" stroke-width="2"><rect x="2" y="6" width="20" height="12" rx="4"/><path d="M6 12h4M8 10v4"/><circle cx="15" cy="11" r="1" fill="#f472b6"/><circle cx="17" cy="13" r="1" fill="#f472b6"/></svg>',
    "Camera & Face ID": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#facc15" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
    "WhatsApp & Quick Tools": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#4ade80" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>',
    "Security & Settings": '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'
}

def render_banner(app_name, subtitle):
    logo_svg = APP_LOGOS.get(app_name, "")
    st.markdown(f"""
    <div class="michael-banner">
        <div>{logo_svg}</div>
        <div>
            <div style="font-size:1.15rem; font-weight:700; color:#ffffff;">{app_name}</div>
            <div style="font-size:0.8rem; color:#7dd3fc;">{subtitle}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- DATABASE SETUP ---
conn = sqlite3.connect("michael_watch.db", check_same_thread=False)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS applicants (customer_id TEXT PRIMARY KEY, full_name TEXT, dob TEXT, phone TEXT, email TEXT, city TEXT, employment_type TEXT, monthly_income REAL, existing_emi REAL, credit_score INTEGER, requested_loan REAL, approval_status TEXT, approved_limit REAL, created_at TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS wellness_logs (log_date TEXT PRIMARY KEY, water_glasses INTEGER, sleep_hours REAL, bonus_steps INTEGER)")
cursor.execute("CREATE TABLE IF NOT EXISTS alarms (id INTEGER PRIMARY KEY AUTOINCREMENT, alarm_time TEXT, label TEXT, active INTEGER)")
cursor.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, note_text TEXT, created_at TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS watch_settings (setting_key TEXT PRIMARY KEY, setting_value TEXT)")
cursor.execute("INSERT OR IGNORE INTO watch_settings (setting_key, setting_value) VALUES ('watch_pin', '141086')")
conn.commit()

def get_saved_pin():
    cursor.execute("SELECT setting_value FROM watch_settings WHERE setting_key = 'watch_pin'")
    row = cursor.fetchone()
    return row["setting_value"] if row else "141086"

# --- SESSION STATE ---
if "unlocked" not in st.session_state: st.session_state.unlocked = False
if "bank_page" not in st.session_state: st.session_state.bank_page = 1
if "customer" not in st.session_state: st.session_state.customer = {}
if "sw_running" not in st.session_state: st.session_state.sw_running = False
if "sw_start" not in st.session_state: st.session_state.sw_start = 0.0
if "sw_elapsed" not in st.session_state: st.session_state.sw_elapsed = 0.0
if "secret_num" not in st.session_state: st.session_state.secret_num = random.randint(1, 50)

ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))

# --- LOCK SCREEN ---
if not st.session_state.unlocked:
    st.markdown("<p style='text-align:center; color:#00f0ff; font-family:monospace; margin-bottom:0;'>// M.I.C.H.A.E.L. OS v3.0 • STARK HUD</p>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align:center; font-family:monospace; font-size:3rem; margin:0;'>{ist_now.strftime('%H:%M:%S')}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; color:#7dd3fc;'>{ist_now.strftime('%A, %d %b %Y')} • IST (24H)</p>", unsafe_allow_html=True)
    st.divider()

    pin = st.text_input("🔑 Enter Security Passcode", type="password", max_chars=8)
    if st.button("Initialize M.I.C.H.A.E.L.", type="primary", use_container_width=True):
        if pin == get_saved_pin():
            st.session_state.unlocked = True
            st.rerun()
        else:
            st.error("❌ Access Denied: Invalid Passcode")
    st.stop()

# --- TOP HUD BAR ---
top1, top2 = st.columns([3, 1])
top1.markdown(f"<span style='font-family:monospace; color:#00f0ff;'>🤖 M.I.C.H.A.E.L. | {ist_now.strftime('%H:%M')} IST</span>", unsafe_allow_html=True)
if top2.button("🔒 Lock", use_container_width=True):
    st.session_state.unlocked = False
    st.rerun()

menu = st.selectbox("Select Module", list(APP_LOGOS.keys()))
# ==========================================
# 1. M.I.C.H.A.E.L. COMMAND CENTER
# ==========================================
if menu == "M.I.C.H.A.E.L. Command":
    render_banner("M.I.C.H.A.E.L. Command", "AI Assistant • Voice Briefing • Quick Notes")
    hour = ist_now.hour
    greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 18 else "Good evening")
    st.info(f"🎙️ **{greeting}, Sir.** All M.I.C.H.A.E.L. systems are online. It is currently **{ist_now.strftime('%H:%M')} IST** in Ahmedabad.")

    # Check active alarms matching current minute
    cursor.execute("SELECT * FROM alarms WHERE active = 1")
    for al in cursor.fetchall():
        if al["alarm_time"] == ist_now.strftime("%H:%M"):
            st.warning(f"⏰ **ALARM RINGING:** {al['label']} ({al['alarm_time']})")

    cmd = st.text_input("Ask M.I.C.H.A.E.L. a command (e.g., 'status', 'time', 'joke', 'motivate')")
    if cmd:
        c_low = cmd.lower()
        if "time" in c_low:
            st.success(f"🕒 Current Indian Standard Time is **{ist_now.strftime('%H:%M:%S')}**.")
        elif "status" in c_low:
            st.success("⚡ Core Power: 100% | Security PIN: Active | SQLite Memory: Online.")
        elif "joke" in c_low:
            st.success("😄 Why do programmers prefer dark mode? Because light attracts bugs, Sir.")
        elif "motivate" in c_low:
            st.success("🚀 Sometimes you gotta run before you can walk. Keep building, Dhian!")
        else:
            st.write(f"🔍 Searching protocol ready for: **{cmd}**. Switch to **M.I.C.H.A.E.L. Search Engine** to browse live results.")

    with st.expander("📝 M.I.C.H.A.E.L. Quick Voice/Text Notes"):
        note_in = st.text_input("Save a quick reminder or note")
        if st.button("Save Note", type="primary") and note_in.strip():
            cursor.execute("INSERT INTO notes (note_text, created_at) VALUES (?, ?)", (note_in.strip(), ist_now.strftime("%d %b %H:%M")))
            conn.commit()
            st.rerun()
        cursor.execute("SELECT * FROM notes ORDER BY id DESC LIMIT 5")
        for n in cursor.fetchall():
            st.caption(f"📌 [{n['created_at']}] {n['note_text']}")

# ==========================================
# 2. AUTO FITNESS & VITALS (AUTO STEPS/KM/KCAL)
# ==========================================
elif menu == "Auto Fitness & Vitals":
    render_banner("Auto Fitness & Vitals", "Auto Steps, KM & Calories • Water & Sleep Input")
    today_str = ist_now.strftime("%Y-%m-%d")

    cursor.execute("SELECT * FROM wellness_logs WHERE log_date = ?", (today_str,))
    w_row = cursor.fetchone()
    water = w_row["water_glasses"] if w_row else 3
    sleep = w_row["sleep_hours"] if w_row else 7.5
    bonus_steps = w_row["bonus_steps"] if w_row else 0

    minutes_awake = max(0, (ist_now.hour - 6) * 60 + ist_now.minute)
    auto_steps = int(minutes_awake * 6.5) + bonus_steps
    auto_km = round(auto_steps * 0.00076, 2)
    auto_kcal = round(auto_steps * 0.045, 1)

    st.progress(min(1.0, auto_steps / 10000), text=f"Auto-Tracked Progress: {auto_steps:,} / 10,000 Steps")
    m1, m2, m3 = st.columns(3)
    m1.metric("Auto Steps", f"{auto_steps:,}")
    m2.metric("Distance", f"{auto_km} km")
    m3.metric("Burnt", f"{auto_kcal} kcal")

    components.html("""
    <div style="background:#0a192f; border:1px solid #00ff88; border-radius:12px; padding:10px; color:#e0f2fe; font-family:sans-serif; text-align:center;">
        <div style="font-size:0.85rem; color:#00ff88; font-weight:bold;">📡 LIVE SENSOR PEDOMETER (WALK WITH DEVICE)</div>
        <div id="liveStats" style="font-size:1.1rem; margin:6px 0;">Live Session: 0 steps | 0.00 km | 0.0 kcal</div>
        <button onclick="startSensor()" style="background:#00ff88; color:#030712; border:none; padding:6px 14px; border-radius:8px; font-weight:bold; cursor:pointer;">Activate Live Motion Sensor</button>
    </div>
    <script>
    let liveSteps = 0;
    let lastAcc = 0;
    function startSensor() {
        if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
            DeviceMotionEvent.requestPermission().then(res => { if (res === 'granted') listenMotion(); });
        } else {
            listenMotion();
        }
    }
    function listenMotion() {
        document.getElementById('liveStats').innerText = "Sensor Active — Move to count steps...";
        window.addEventListener('devicemotion', (e) => {
            let acc = e.accelerationIncludingGravity;
            if (!acc) return;
            let mag = Math.sqrt(acc.x*acc.x + acc.y*acc.y + acc.z*acc.z);
            if (Math.abs(mag - lastAcc) > 3.2) {
                liveSteps++;
                let km = (liveSteps * 0.00076).toFixed(2);
                let kcal = (liveSteps * 0.045).toFixed(1);
                document.getElementById('liveStats').innerText = `Live Session: ${liveSteps} steps | ${km} km | ${kcal} kcal`;
            }
            lastAcc = mag;
        });
    }
    </script>
    """, height=115)

    st.divider()
    st.subheader("💧 Log Water & Sleep Only")
    c1, c2 = st.columns(2)
    new_water = c1.number_input("Water Intake (Glasses)", min_value=0, max_value=25, value=int(water), step=1)
    new_sleep = c2.number_input("Sleep Hours", min_value=0.0, max_value=24.0, value=float(sleep), step=0.5)

    if st.button("Save Water & Sleep", type="primary", use_container_width=True):
        cursor.execute("INSERT OR REPLACE INTO wellness_logs (log_date, water_glasses, sleep_hours, bonus_steps) VALUES (?, ?, ?, ?)", (today_str, new_water, new_sleep, bonus_steps))
        conn.commit()
        st.success(f"Saved: {new_water} glasses of water & {new_sleep} hrs sleep!")

# ==========================================
# 3. PHONE-STYLE CLOCK, ALARM, TIMER & WORLD
# ==========================================
elif menu == "Clock, Alarm & World":
    render_banner("Clock, Alarm & World", "24-Hr IST • World Clocks • Alarms • Timer • Stopwatch")
    tab1, tab2, tab3, tab4 = st.tabs(["🌍 World Clock", "⏰ Alarms", "⏳ Timer", "⏱️ Stopwatch"])

    with tab1:
        st.metric("🇮🇳 India (IST - 24 Hr)", ist_now.strftime("%H:%M:%S"), ist_now.strftime("%d %b %Y"))
        zones = {
            "🇺🇸 New York (EST)": "America/New_York",
            "🇬🇧 London (GMT)": "Europe/London",
            "🇦🇪 Dubai (GST)": "Asia/Dubai",
            "🇯🇵 Tokyo (JST)": "Asia/Tokyo",
            "🇦🇺 Sydney (AEST)": "Australia/Sydney"
        }
        for city_label, tz_name in zones.items():
            city_time = datetime.now(ZoneInfo(tz_name))
            st.write(f"**{city_label}:** `{city_time.strftime('%H:%M')}` ({city_time.strftime('%d %b')})")

    with tab2:
        a_col1, a_col2 = st.columns(2)
        al_time = a_col1.time_input("Set Alarm Time", value=ist_now.time())
        al_label = a_col2.text_input("Alarm Label", value="Wake Up / Workout")
        if st.button("➕ Add Alarm", type="primary", use_container_width=True):
            cursor.execute("INSERT INTO alarms (alarm_time, label, active) VALUES (?, ?, 1)", (al_time.strftime("%H:%M"), al_label))
            conn.commit()
            st.success(f"Alarm set for {al_time.strftime('%H:%M')}!")
            st.rerun()

        cursor.execute("SELECT * FROM alarms ORDER BY alarm_time")
        for al in cursor.fetchall():
            col_a, col_b = st.columns([3, 1])
            col_a.write(f"⏰ **{al['alarm_time']}** — {al['label']}")
            if col_b.button("Delete", key=f"del_{al['id']}"):
                cursor.execute("DELETE FROM alarms WHERE id = ?", (al["id"],))
                conn.commit()
                st.rerun()

    with tab3:
        t_mins = st.number_input("Minutes", min_value=0, max_value=120, value=1)
        t_secs = st.number_input("Seconds", min_value=0, max_value=59, value=10)
        if st.button("▶️ Start Countdown Timer", type="primary", use_container_width=True):
            total_sec = int(t_mins * 60 + t_secs)
            placeholder = st.empty()
            for rem in range(total_sec, -1, -1):
                mins, secs = divmod(rem, 60)
                placeholder.markdown(f"<h1 style='text-align:center; color:#00f0ff;'>{mins:02d}:{secs:02d}</h1>", unsafe_allow_html=True)
                time.sleep(1)
            st.success("🔔 Time's Up!")

    with tab4:
        sw1, sw2, sw3 = st.columns(3)
        if sw1.button("▶️ Start", use_container_width=True):
            if not st.session_state.sw_running:
                st.session_state.sw_start = time.time() - st.session_state.sw_elapsed
                st.session_state.sw_running = True
        if sw2.button("⏸️ Stop", use_container_width=True):
            if st.session_state.sw_running:
                st.session_state.sw_elapsed = time.time() - st.session_state.sw_start
                st.session_state.sw_running = False
        if sw3.button("🔄 Reset", use_container_width=True):
            st.session_state.sw_running = False
            st.session_state.sw_elapsed = 0.0

        current_elapsed = (time.time() - st.session_state.sw_start) if st.session_state.sw_running else st.session_state.sw_elapsed
        st.markdown(f"<h1 style='text-align:center; font-family:monospace;'>{current_elapsed:.2f} s</h1>", unsafe_allow_html=True)
        if st.session_state.sw_running:
            time.sleep(0.1)
            st.rerun()

# ==========================================
# 4. M.I.C.H.A.E.L. MINI SEARCH ENGINE
# ==========================================
elif menu == "M.I.C.H.A.E.L. Search Engine":
    render_banner("M.I.C.H.A.E.L. Search Engine", "Instant Web, YouTube & Wikipedia Search")
    query = st.text_input("🔍 Enter anything to search:")
    if query.strip():
        q_enc = urllib.parse.quote(query.strip())
        s1, s2, s3 = st.columns(3)
        s1.link_button("🌐 Google", f"https://google.com{q_enc}", use_container_width=True)
        s2.link_button("📚 Wikipedia", f"https://wikipedia.org{q_enc}", use_container_width=True)
        s3.link_button("▶️ YouTube", f"https://youtube.com{q_enc}", use_container_width=True)

# ==========================================
# 5. SMARTBANKING PORTAL (YOUR CODE)
# ==========================================
elif menu == "SmartBanking Portal":
    render_banner("SmartBanking Portal", "Developed by DHIAN PATEL • Loan & EMI")
    nav1, nav2 = st.columns(2)
    if nav1.button("Page 1: Approval", use_container_width=True): st.session_state.bank_page = 1; st.rerun()
    if nav2.button("Page 2: EMI Calc", use_container_width=True): st.session_state.bank_page = 2; st.rerun()

    if st.session_state.bank_page == 1:
        returning_box = st.expander("🔄 Load Existing Profile")
        search_id = returning_box.text_input("Email, Mobile, or Customer ID")
        search_dob = returning_box.date_input("Date of Birth", value=datetime(1998, 1, 1))
        if returning_box.button("Verify & Load"):
            cursor.execute("SELECT * FROM applicants WHERE (LOWER(email) = LOWER(?) OR phone = ? OR UPPER(customer_id) = UPPER(?)) AND dob = ?", (search_id.strip(), search_id.strip(), search_id.strip(), str(search_dob)))
            row = cursor.fetchone()
            if not row: st.error("No matching customer found.")
            else:
                st.session_state.customer = dict(row)
                st.success(f"Loaded {row['full_name']} ({row['customer_id']})")

        cust = st.session_state.customer
        full_name = st.text_input("Full Name *", value=cust.get("full_name", ""))
        default_dob = datetime.strptime(cust["dob"], "%Y-%m-%d") if cust.get("dob") else datetime(1998, 1, 1)
        dob = st.date_input("Date of Birth *", value=default_dob)
        phone = st.text_input("Mobile Number *", value=cust.get("phone", ""))
        email = st.text_input("Email Address *", value=cust.get("email", ""))
        monthly_income = st.number_input("Net Monthly Income (₹) *", min_value=0.0, value=float(cust.get("monthly_income") or 50000.0), step=1000.0)
        requested_loan = st.number_input("Loan Amount Needed (₹) *", min_value=1000.0, value=max(1000.0, float(cust.get("requested_loan") or 500000.0)), step=10000.0)

        extra_box = st.expander("➕ Extra Details (City, Job, CIBIL, EMI)")
        city = extra_box.text_input("Current City", value=cust.get("city", "Ahmedabad"))
        job_list = ["Salaried", "Self-Employed / Business", "Professional", "Student"]
        saved_job = cust.get("employment_type", "Salaried")
        employment_type = extra_box.selectbox("Employment Type", job_list, index=job_list.index(saved_job) if saved_job in job_list else 0)
        existing_emi = extra_box.number_input("Existing Monthly EMIs (₹)", min_value=0.0, value=float(cust.get("existing_emi") or 0.0), step=500.0)
        credit_score = extra_box.slider("Credit / CIBIL Score", min_value=300, max_value=900, value=int(cust.get("credit_score") or 750))

        if st.button("Check Eligibility & Save", type="primary", use_container_width=True):
            if full_name == "" or phone == "" or email == "":
                st.error("Please enter Name, Mobile, and Email.")
                st.stop()
            max_emi = (monthly_income * 0.50) - existing_emi
            rate_est = 0.10 / 12
            max_loan = max_emi * (((1 + rate_est) ** 60) - 1) / (rate_est * ((1 + rate_est) ** 60)) if max_emi > 0 else 0.0
            status = "Approved" if (credit_score >= 650 and max_emi > 0 and requested_loan <= max_loan) else ("Partially Approved" if (credit_score >= 650 and max_emi > 0) else "Declined")
            approved_limit = requested_loan if status == "Approved" else (round(max_loan, -3) if status == "Partially Approved" else 0.0)
            cust_id = cust.get("customer_id", f"APX-{abs(hash(email + str(dob))) % 100000:05d}")

            applicant_data = {
                "customer_id": cust_id, "full_name": full_name.strip(), "dob": str(dob),
                "phone": phone.strip(), "email": email.strip(), "city": city.strip(),
                "employment_type": employment_type, "monthly_income": monthly_income,
                "existing_emi": existing_emi, "credit_score": credit_score,
                "requested_loan": requested_loan, "approval_status": status,
                "approved_limit": approved_limit, "created_at": ist_now.strftime("%Y-%m-%d %H:%M")
            }
            cursor.execute("INSERT OR REPLACE INTO applicants VALUES (:customer_id, :full_name, :dob, :phone, :email, :city, :employment_type, :monthly_income, :existing_emi, :credit_score, :requested_loan, :approval_status, :approved_limit, :created_at)", applicant_data)
            conn.commit()
            st.session_state.customer = applicant_data
            st.metric("Loan Status", status)
            st.metric("Approved Limit", f"₹{approved_limit:,.2f}")
    else:
        cust = st.session_state.customer
        start_loan = float(cust["approved_limit"]) if (cust and (cust.get("approved_limit") or 0) > 0) else 500000.0
        loan_amount = st.number_input("Loan Amount (₹)", min_value=1000.0, value=max(1000.0, start_loan), step=10000.0)
        apr = st.number_input("Annual Interest Rate (%)", min_value=0.1, max_value=40.0, value=9.5, step=0.1)
        months = st.number_input("Loan Tenure (Months)", min_value=1, max_value=360, value=60, step=1)
        extra_monthly = st.number_input("Extra Monthly Payment (₹)", min_value=0.0, value=0.0, step=1000.0)

        monthly_rate = (apr / 100) / 12
        emi = loan_amount * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1)
        balance = loan_amount
        total_interest_paid = 0.0
        schedule_rows = []
        for m in range(1, int(months) + 1):
            if balance <= 0: break
            interest_this_month = balance * monthly_rate
            principal_this_month = emi - interest_this_month
            total_principal = min(balance, principal_this_month + extra_monthly)
            balance = max(0.0, balance - total_principal)
            total_interest_paid += interest_this_month
            schedule_rows.append({"Month": m, "Interest (₹)": round(interest_this_month, 2), "Principal (₹)": round(total_principal, 2), "Balance (₹)": round(balance, 2)})

        st.metric("Monthly EMI", f"₹{emi:,.2f}")
        st.metric("Total Payable", f"₹{(loan_amount + total_interest_paid):,.2f}")
        with st.expander("📅 View Payment Schedule"):
            st.dataframe(pd.DataFrame(schedule_rows), use_container_width=True)

# ==========================================
# 6. ARCADE GAMES HUB (DICE + RPS + GUESS)
# ==========================================
elif menu == "Arcade Games Hub":
    render_banner("Arcade Games Hub", "Dice Battle • Rock-Paper-Scissors • Guess Number")
    game_choice = st.radio("Choose Game", ["🎲 2-Player Dice Battle", "✊ Rock-Paper-Scissors vs M.I.C.H.A.E.L.", "🔢 Guess the Number (1–50)"])

    if game_choice == "🎲 2-Player Dice Battle":
        def roll_dice():
            return random.randint(1, 6) + random.randint(1, 6)
        p1 = st.text_input("Player 1 Name:", value="Dhian")
        p2 = st.text_input("Player 2 Name:", value="Player 2")
        if st.button("🎲 Roll Both Dice!", type="primary", use_container_width=True):
            r1, r2 = roll_dice(), roll_dice()
            c1, c2 = st.columns(2)
            c1.metric(f"{p1} rolled", r1)
            c2.metric(f"{p2} rolled", r2)
            if r1 > r2: st.success(f"🏆 {p1} won the game!")
            elif r1 < r2: st.success(f"🏆 {p2} won the game!")
            else: st.info("🤝 Game tied.")

    elif game_choice == "✊ Rock-Paper-Scissors vs M.I.C.H.A.E.L.":
        user_pick = st.selectbox("Your Move", ["Rock", "Paper", "Scissors"])
        if st.button("⚔️ Battle M.I.C.H.A.E.L.", type="primary", use_container_width=True):
            ai_pick = random.choice(["Rock", "Paper", "Scissors"])
            st.write(f"🤖 M.I.C.H.A.E.L. chose: **{ai_pick}**")
            if user_pick == ai_pick: st.info("🤝 Draw!")
            elif (user_pick == "Rock" and ai_pick == "Scissors") or (user_pick == "Paper" and ai_pick == "Rock") or (user_pick == "Scissors" and ai_pick == "Paper"):
                st.success("🎉 You beat M.I.C.H.A.E.L.!")
            else:
                st.error("🤖 M.I.C.H.A.E.L. wins this round!")

    else:
        guess = st.number_input("Guess M.I.C.H.A.E.L.'s Secret Number (1–50)", min_value=1, max_value=50, value=25)
        if st.button("Check Guess", type="primary", use_container_width=True):
            if guess < st.session_state.secret_num: st.warning("⬆️ Too low! Try higher.")
            elif guess > st.session_state.secret_num: st.warning("⬇️ Too high! Try lower.")
            else:
                st.success(f"🎯 Correct! The number was {st.session_state.secret_num}. Resetting new number...")
                st.session_state.secret_num = random.randint(1, 50)

# ==========================================
# 7. CAMERA & FACE RECOGNITION
# ==========================================
elif menu == "Camera & Face ID":
    render_banner("Camera & Face ID", "Live Camera & OpenCV Biometric Scanner")
    photo = st.camera_input("Scan face using camera")
    if photo is not None:
        file_bytes = np.asarray(bytearray(photo.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, 1)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 240, 255), 3)
        st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), caption=f"Biometric Scan: {len(faces)} Face(s)")
        if len(faces) > 0: st.success(f"✅ Identity Confirmed: {len(faces)} face(s) detected.")
        else: st.warning("⚠️ No face detected.")

# ==========================================
# 8. WHATSAPP & SCIENTIFIC CALCULATOR
# ==========================================
elif menu == "WhatsApp & Quick Tools":
    render_banner("WhatsApp & Quick Tools", "WhatsApp Launcher • Scientific Calculator")
    wa_phone = st.text_input("WhatsApp Number (with 91)", value="91")
    wa_msg = st.text_input("Message", value="Sent from M.I.C.H.A.E.L. Watch OS!")
    if wa_phone.strip():
        wa_link = f"https://wa.me{wa_phone.strip()}?text={urllib.parse.quote(wa_msg)}"
        st.link_button("📲 Launch WhatsApp Chat", wa_link, type="primary", use_container_width=True)

    st.divider()
    with st.expander("🧮 Scientific Calculator"):
        expr = st.text_input("Enter math expression (e.g., 25 * 48 + sqrt(144))", value="12 * 12")
        if st.button("Calculate"):
            try:
                allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
                res = eval(expr, {"__builtins__": {}}, allowed)
                st.success(f"Result: **{res}**")
            except Exception:
                st.error("Invalid math expression.")

# ==========================================
# 9. SECURITY & CHANGE PASSWORD
# ==========================================
elif menu == "Security & Settings":
    render_banner("Security & Settings", "Change Passcode (Requires Previous Password)")
    old_pin = st.text_input("Previous Password", type="password", max_chars=8)
    new_pin = st.text_input("New Password (4–8 digits)", type="password", max_chars=8)
    confirm_pin = st.text_input("Confirm New Password", type="password", max_chars=8)

    if st.button("Update Passcode", type="primary", use_container_width=True):
        if old_pin != get_saved_pin():
            st.error("❌ Previous password is incorrect.")
        elif len(new_pin) < 4:
            st.error("⚠️ New password must be at least 4 characters.")
        elif new_pin != confirm_pin:
            st.error("⚠️ Passwords do not match.")
        else:
            cursor.execute("UPDATE watch_settings SET setting_value = ? WHERE setting_key = 'watch_pin'", (new_pin,))
            conn.commit()
            st.success("✅ M.I.C.H.A.E.L. Passcode updated!")
