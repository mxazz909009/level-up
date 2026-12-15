import json
import random
from datetime import date, datetime
from pathlib import Path

import streamlit as st
from groq import Groq

# =========================================================
# LEVEL UP — personalized personal-growth app
# Dark luxury: black, silver, purple
# =========================================================
st.set_page_config(
    page_title="LEVEL UP",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

MOTTO = "Small steps. Real progress."
DATA_FILE = Path("level_up_data.json")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --purple:#a88aff; --purple2:#7553c9; --panel:#17151f; --muted:#aaa5b8; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:radial-gradient(circle at 85% 0%,#24183e 0%,#111016 36%,#0b0a0f 78%); color:#f6f3ff; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.035em; }
[data-testid="stSidebar"] { background:#100e16; border-right:1px solid #292333; }
.hero { padding:28px 30px; border:1px solid #3a2b5c; border-radius:22px; background:linear-gradient(120deg,rgba(112,75,216,.22),rgba(255,255,255,.025)); margin-bottom:20px; }
.kicker { color:#c2afff; font-size:11px; font-weight:700; letter-spacing:.18em; text-transform:uppercase; }
.hero-title { font-family:'Space Grotesk',sans-serif; color:#fff; font-size:clamp(30px,4vw,44px); font-weight:700; margin:5px 0 4px; }
.hero-sub { color:#c3bdcf; font-size:15px; }
.motto { color:#d5c7ff; font-size:14px; letter-spacing:.04em; margin-top:10px; font-weight:600; }
.tile { background:linear-gradient(145deg,#211a30,#17151f); border:1px solid #383047; border-radius:17px; padding:17px; min-height:115px; }
.tile-icon { font-size:23px; margin-bottom:8px; }
.tile-title { color:#fff; font-weight:700; font-size:16px; }
.tile-sub { color:#aaa5b8; font-size:12px; margin-top:4px; }
.panel { background:rgba(23,21,31,.92); border:1px solid #302a3d; border-radius:18px; padding:18px 20px; margin:8px 0 16px; }
.muted { color:#aaa5b8; font-size:13px; }
div.stButton > button { border-radius:12px; border:1px solid #7655ca; background:linear-gradient(120deg,#7655ca,#4e348e); color:white; font-weight:700; }
div.stButton > button:hover { border-color:#b49aff; color:white; }
[data-testid="stMetric"] { background:#17151f; border:1px solid #302a3d; padding:14px; border-radius:14px; }
div[data-testid="stProgressBar"] > div > div { background:#9b70d0; }
.small-note { color:#aaa5b8; font-size:12px; }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------
DEFAULTS = {
    "page": "Home",
    "profile_name": "",
    "profile_gender": "Prefer not to say",
    "profile_goals": ["Build confidence", "Create better habits"],
    "profile_focus": "Build a balanced routine",
    "profile_routine": "I'm still figuring things out",
    "profile_minutes": "15–30 minutes",
    "quiz_done": False,
    "hair_type": "Not sure",
    "hair_goal": "Easy everyday routine",
    "skin_type": "Not sure",
    "skin_concern": "Basic skincare",
    "fitness_goal": "Overall fitness",
    "daily_tasks": [],
    "task_date": "",
    "completed": {},
    "all_time_completions": 0,
    "awarded": {},
    "coins": 0,
    "xp": 0,
    "level": 1,
    "owned_items": [],
    "equipped_items": {"outfit": "Starter outfit", "hair": "Starter hair", "accessory": "None"},
    "avatar_name": "My Avatar",
    "avatar_skin": "Warm",
    "avatar_hair": "Curly",
    "avatar_hair_color": "Dark brown",
    "avatar_outfit": "Starter outfit",
    "avatar_accessory": "None",
    "friends": [],
    "friend_code": "",
    "challenges": [],
    "fragrance_saved": [],
    "texting_history": [],
    "conversation_history": [],
    "snack_history": [],
    "hair_advice": "",
    "last_task_generation": "",
    "active_days": [],
    "journal_entries": {},
    "academy_completed": {},
    "roadmap_goals": [],
    "style_board": [],
    "focus_sessions": 0,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value

today_key = str(date.today())

# Keep the checklist for the day stable. If the date changes, make a new list
# but retain the completion history for all-time progress.
if st.session_state.task_date != today_key:
    st.session_state.task_date = today_key
    st.session_state.completed.setdefault(today_key, [])
    if st.session_state.quiz_done and not st.session_state.daily_tasks:
        st.session_state.daily_tasks = []

# ---------------- AI CONNECTION ----------------
def get_client():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    if not key:
        return None
    try:
        return Groq(api_key=key)
    except Exception:
        return None


def ask_ai(instructions, user_prompt, max_tokens=550):
    client = get_client()
    if client is None:
        return None
