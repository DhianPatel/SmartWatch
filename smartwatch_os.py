from datetime import datetime
from zoneinfo import ZoneInfo
import random
import sqlite3
import urllib.parse
import cv2
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dhian's SmartWatch OS", page_icon="⌚", layout="centered")
st.caption("Designed and Developed by DHIAN PATEL")
# --- CUSTOM CODING WALLPAPER & WATCH STYLING ---
st.markdown("""
<style>
.stApp {
    background-color: #050a0e;
    background-image: 
        radial-gradient(rgba(0, 255, 136, 0.14) 1px, transparent 1px),
        linear-gradient(135deg, #050a0e 0%, #0a192f 50%, #020c1b 100%);
    background-size: 22px 22px, 100% 100%;
    color: #e6f1ff;
}
.block-container {
    max-width: 480px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    background: rgba(10, 22, 34, 0.86);
    border: 2px solid #00ff88;
    border-radius: 28px;
    box-shadow: 0 0 25px rgba(0, 255, 136, 0.25);
}
.app-header {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(0, 255, 136, 0.08);
    padding: 10px 14px;
    border-radius: 14px;
    border-left: 4px solid #00ff88;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# --- CUSTOM SVG LOGOS FOR EACH APP & GAME ---
APP_LOGOS = {
    "Home & Fitness": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#00ff88" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "SmartBanking Portal": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2"><path d="M3 21h18M3 10h18M5 6l7-3 7 3M4 10v11M20 10v11M8 14v3M12 14v3M16 14v3"/></svg>',
    "Dice Game": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#f472b6" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.5" fill="#f472b6"/><circle cx="15.5" cy="8.5" r="1.5" fill="#f472b6"/><circle cx="12" cy="12" r="1.5" fill="#f472b6"/><circle cx="8.5" cy="15.5" r="1.5" fill="#f472b6"/><circle cx="15.5" cy="15.5" r="1.5" fill="#f472b6"/></svg>',
    "Camera & Face ID": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#facc15" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
    "WhatsApp Quick-Chat": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#4ade80" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>',
    "Watch Settings & Security": '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>'
}

def render_app_banner(app_name, subtitle):
    logo_svg = APP_LOGOS.get(app_name, "")
    st.markdown(f"""
    <div class="app-header">
        <div>{logo_svg}</div>
        <div>
            <div style="font-size:1.15rem; font-weight:700; color:#ffffff;">{app_name}</div>
            <div style="font-size:0.8rem; color:#94a3b8;">{subtitle}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- DATABASE SETUP ---
conn = sqlite3.connect("smartwatch_system.db", check_same_thread=False)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS applicants (customer_id TEXT PRIMARY KEY, full_name TEXT, dob TEXT, phone TEXT, email TEXT, city TEXT, employment_type TEXT, monthly_income REAL, existing_emi REAL, credit_score INTEGER, requested_loan REAL, approval_status TEXT, approved_limit REAL, created_at TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS fitness_v2 (log_date TEXT PRIMARY KEY, steps INTEGER, heart_rate INTEGER, calories REAL, water_glasses INTEGER, sleep_hours REAL, workout_mode TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS watch_settings (setting_key TEXT PRIMARY KEY, setting_value TEXT)")
cursor.execute("INSERT OR IGNORE INTO watch_settings (setting_key, setting_value) VALUES ('watch_pin', '141086')")
conn.commit()

def get_saved_pin():
    cursor.execute("SELECT setting_value FROM watch_settings WHERE setting_key = 'watch_pin'")
    row = cursor.fetchone()
    return row["setting_value"] if row else "141086"

# --- SESSION STATE ---
if "unlocked" not in st.session_state: st.session_state.unlocked = False
if "app_screen" not in st.session_state: st.session_state.app_screen = "Home & Fitness"
if "bank_page" not in st.session_state: st.session_state.bank_page = 1
if "customer" not in st.session_state: st.session_state.customer = {}

ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))

# --- LOCK SCREEN ---
if not st.session_state.unlocked:
    st.markdown("<p style='text-align:center; color:#00ff88; font-family:monospace; margin-bottom:0;'>// DHIAN_OS v2.0 • SYSTEM LOCKED</p>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align:center; font-family:monospace; font-size:3rem; margin:0;'>{ist_now.strftime('%H:%M:%S')}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; color:#94a3b8;'>{ist_now.strftime('%A, %d %b %Y')} • IST (24H)</p>", unsafe_allow_html=True)
    st.divider()

    pin = st.text_input("🔑 Enter Watch Password", type="password", max_chars=8)
    if st.button("Unlock System", type="primary", use_container_width=True):
        if pin == get_saved_pin():
            st.session_state.unlocked = True
            st.rerun()
        else:
            st.error("❌ Access Denied: Incorrect Password")
    st.stop()

# --- TOP WATCH STATUS BAR ---
top1, top2 = st.columns([3, 1])
top1.markdown(f"<span style='font-family:monospace; color:#00ff88;'>⌚ {ist_now.strftime('%H:%M')} IST</span>", unsafe_allow_html=True)
if top2.button("🔒 Lock", use_container_width=True):
    st.session_state.unlocked = False
    st.rerun()

menu = st.selectbox("Select Watch App", list(APP_LOGOS.keys()))
st.session_state.app_screen = menu #Dhian Patel

# ==========================================
# APP 1: EXPANDED FITNESS & HEALTH HUB
# ==========================================
if menu == "Home & Fitness":
    render_app_banner("Home & Fitness", f"24-Hr IST: {ist_now.strftime('%H:%M:%S')} • Activity & Vitals")
    today_str = ist_now.strftime("%Y-%m-%d")

    cursor.execute("SELECT * FROM fitness_v2 WHERE log_date = ?", (today_str,))
    fit = cursor.fetchone()
    steps = fit["steps"] if fit else 5200
    hr = fit["heart_rate"] if fit else 74
    water = fit["water_glasses"] if fit else 4
    sleep = fit["sleep_hours"] if fit else 7.5
    workout = fit["workout_mode"] if fit else "Walking"
    calories = round(steps * 0.045, 1)

    # Progress toward 10,000 steps goal
    st.progress(min(1.0, steps / 10000), text=f"Daily Step Goal: {steps:,} / 10,000 steps")

    r1c1, r1c2, r1c3 = st.columns(3)
    r1c1.metric("Heart Rate", f"{hr} bpm")
    r1c2.metric("Calories", f"{calories} kcal")
    r1c3.metric("Water", f"{water} / 8 🥤")

    r2c1, r2c2 = st.columns(2)
    r2c1.metric("Sleep", f"{sleep} hrs")
    r2c2.metric("Active Mode", workout)

    with st.expander("🏃 Update Today's Fitness & Vitals"):
        new_steps = st.number_input("Steps Count", min_value=0, value=int(steps), step=500)
        new_hr = st.slider("Heart Rate (BPM)", min_value=45, max_value=200, value=int(hr))
        new_water = st.number_input("Water Intake (Glasses)", min_value=0, max_value=20, value=int(water), step=1)
        new_sleep = st.number_input("Sleep Duration (Hours)", min_value=0.0, max_value=24.0, value=float(sleep), step=0.5)
        modes = ["Walking", "Running", "Cycling", "Gym / Weights", "Yoga"]
        new_workout = st.selectbox("Workout Mode", modes, index=modes.index(workout) if workout in modes else 0)

        if st.button("Save Fitness Log", type="primary", use_container_width=True):
            new_cals = round(new_steps * 0.045, 1)
            cursor.execute("""
                INSERT OR REPLACE INTO fitness_v2 (log_date, steps, heart_rate, calories, water_glasses, sleep_hours, workout_mode)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (today_str, new_steps, new_hr, new_cals, new_water, new_sleep, new_workout))
            conn.commit()
            st.success("Fitness vitals saved!")
            st.rerun()

    with st.expander("⚖️ Quick BMI Calculator"):
        w_kg = st.number_input("Weight (kg)", min_value=20.0, max_value=250.0, value=68.0, step=0.5)
        h_cm = st.number_input("Height (cm)", min_value=100.0, max_value=230.0, value=172.0, step=1.0)
        bmi = round(w_kg / ((h_cm / 100) ** 2), 1)
        bmi_cat = "Underweight" if bmi < 18.5 else ("Normal" if bmi < 25 else ("Overweight" if bmi < 30 else "Obese"))
        st.info(f"Your BMI: **{bmi}** ({bmi_cat})")

# ==========================================
# APP 2: SMARTBANKING PORTAL
# ==========================================
elif menu == "SmartBanking Portal":
    render_app_banner("SmartBanking Portal", "Developed by DHIAN PATEL • Loan & EMI")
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
# APP 3: 2-PLAYER DICE GAME
# ==========================================
elif menu == "Dice Game":
    render_app_banner("Dice Game", "2-Player Mini Arcade Game")

    def roll_dice():
        return random.randint(1, 6) + random.randint(1, 6)

    player1 = st.text_input("Enter Player 1 name:", value="Dhian")
    player2 = st.text_input("Enter Player 2 name:", value="Player 2")

    if st.button("🎲 Roll Both Dice!", type="primary", use_container_width=True):
        roll1 = roll_dice()
        roll2 = roll_dice()

        c1, c2 = st.columns(2)
        c1.metric(f"{player1} rolled", roll1)
        c2.metric(f"{player2} rolled", roll2)

        if roll1 > roll2:
            st.success(f"🏆 {player1} won the game!")
        elif roll1 < roll2:
            st.success(f"🏆 {player2} won the game!")
        else:
            st.info("🤝 Game tied.")

# ==========================================
# APP 4: CAMERA & FACE RECOGNITION
# ==========================================
elif menu == "Camera & Face ID":
    render_app_banner("Camera & Face ID", "Live Camera & OpenCV Face Scanner")
    photo = st.camera_input("Take a photo to scan faces")
    if photo is not None:
        file_bytes = np.asarray(bytearray(photo.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, 1)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 136), 3)

        st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), caption=f"Faces Detected: {len(faces)}")
        if len(faces) > 0:
            st.success(f"✅ {len(faces)} face(s) recognized!")
        else:
            st.warning("No face detected. Try facing the camera clearly.")

# ==========================================
# APP 5: WHATSAPP QUICK-CHAT
# ==========================================
elif menu == "WhatsApp Quick-Chat":
    render_app_banner("WhatsApp Quick-Chat", "Direct Number Launcher")
    wa_phone = st.text_input("Phone Number (with country code, e.g. 91)", value="91")
    wa_msg = st.text_area("Message", value="Hello from Dhian's SmartWatch OS!")

    if wa_phone.strip():
        encoded_msg = urllib.parse.quote(wa_msg)
        wa_link = f"https://wa.me{wa_phone.strip()}?text={encoded_msg}"
        st.link_button("📲 Open in WhatsApp", wa_link, type="primary", use_container_width=True)

# ==========================================
# APP 6: WATCH SETTINGS & CHANGE PASSWORD
# ==========================================
elif menu == "Watch Settings & Security":
    render_app_banner("Watch Settings & Security", "Change Watch Lock PIN")
    st.caption("Verify your previous password to set a new lock PIN.")

    old_pin = st.text_input("Previous Password", type="password", max_chars=8)
    new_pin = st.text_input("New Password (4–8 digits)", type="password", max_chars=8)
    confirm_pin = st.text_input("Confirm New Password", type="password", max_chars=8)

    if st.button("Update Password", type="primary", use_container_width=True):
        current_saved_pin = get_saved_pin()
        if old_pin != current_saved_pin:
            st.error("❌ Previous password is incorrect.")
        elif len(new_pin) < 4:
            st.error("⚠️ New password must be at least 4 characters.")
        elif new_pin != confirm_pin:
            st.error("⚠️ New password and confirmation do not match.")
        else:
            cursor.execute("UPDATE watch_settings SET setting_value = ? WHERE setting_key = 'watch_pin'", (new_pin,))
            conn.commit()
            st.success("✅ Watch password updated! Use your new password next time you unlock.")
