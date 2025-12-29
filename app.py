# 🌿 FocusFlow – Ultimate Digital Detox App
# Features added:
# 1️⃣ Weekly Summary Cards
# 2️⃣ Goal Progress Tracker
# 3️⃣ Automatic Daily Reset

import streamlit as st
import sqlite3
import time
import pandas as pd
from datetime import datetime, date

# ---------------- CONFIG ----------------
st.set_page_config(page_title="FocusFlow", page_icon="⚡", layout="centered")

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("focus.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            focus_minutes INTEGER,
            focus_seconds INTEGER,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------- SESSION STATE ----------------
if "seconds" not in st.session_state:
    st.session_state.seconds = 0

if "running" not in st.session_state:
    st.session_state.running = False

if "last_date" not in st.session_state:
    st.session_state.last_date = str(date.today())

# ---------------- AUTO RESET DAILY ----------------
if st.session_state.last_date != str(date.today()):
    st.session_state.seconds = 0
    st.session_state.last_date = str(date.today())

# ---------------- UI HEADER ----------------
st.markdown("""
<h1 style='text-align:center; color:#7c7cff;'>⚡ FocusFlow</h1>
<p style='text-align:center;'>Build focus. Build discipline.</p>
""", unsafe_allow_html=True)

# ---------------- CONTROLS ----------------
col1, col2 = st.columns(2)

with col1:
    if st.button("▶ Start"):
        st.session_state.running = True

with col2:
    if st.button("⏹ Stop"):
        st.session_state.running = False

# ---------------- TIMER ----------------
if st.session_state.running:
    time.sleep(1)
    st.session_state.seconds += 1
    st.rerun()

minutes = st.session_state.seconds // 60
seconds = st.session_state.seconds % 60

st.markdown(f"<h2 style='text-align:center;'>⏱ {minutes:02d}:{seconds:02d}</h2>", unsafe_allow_html=True)

# ---------------- GOAL PROGRESS ----------------
goal = st.slider("🎯 Daily Focus Goal (minutes)", 10, 180, 60)
progress = min(100, int((minutes / goal) * 100))
st.progress(progress)
st.write(f"Progress: {progress}%")

# ---------------- SAVE DATA ----------------
if st.button("💾 Save Today’s Progress"):
    conn = sqlite3.connect("focus.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO sessions (focus_minutes, focus_seconds, date) VALUES (?, ?, ?)",
        (minutes, seconds, str(date.today()))
    )
    conn.commit()
    conn.close()
    st.success("Progress saved successfully! 🎉")

# ---------------- WEEKLY SUMMARY ----------------
st.subheader("📊 Weekly Summary")
conn = sqlite3.connect("focus.db")
df = pd.read_sql("SELECT date, focus_minutes FROM sessions", conn)
conn.close()

if not df.empty:
    weekly = df.groupby("date")["focus_minutes"].sum()
    st.bar_chart(weekly)
else:
    st.info("No data recorded yet.")

# ---------------- RESET ----------------
if st.button("🔄 Reset Timer"):
    st.session_state.seconds = 0
    st.session_state.running = False

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Stay focused. Small steps every day 🚀")