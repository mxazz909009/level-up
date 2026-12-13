import json
import random
from datetime import date
from pathlib import Path

import streamlit as st
from PIL import Image

APP_NAME = "LEVEL UP"
DATA_FILE = Path("level_up_data.json")

st.set_page_config(page_title=APP_NAME, page_icon="✦", layout="wide")

# ---------- Dark luxury styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root { --purple:#9b7bff; --silver:#c9c8d2; --muted:#9995a8; }
.stApp {
    background: radial-gradient(ellipse at top right, #24183e 0%, #111018 42%, #09090d 100%);
    color: #f4f1fa;
    font-family: 'DM Sans', sans-serif;
}
h1,h2,h3 { color:#f6f2ff !important; }
.hero-title { font-family:'Playfair Display',serif; font-size:3.2rem; font-weight:700;
    letter-spacing:2px; background:linear-gradient(90deg,#fff,#bca9ff);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.subtle { color:var(--muted); }
.panel {
    background:linear-gradient(145deg,rgba(35,31,48,.94),rgba(19,18,27,.96));
    border:1px solid rgba(185,166,255,.22); border-radius:18px;
    padding:20px 22px; margin:8px 0 16px 0;
    box-shadow:0 10px 30px rgba(0,0,0,.18);
}
.metric { font-size:2rem; font-weight:700; color:#c8b7ff; }
div[data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#7452d6,#c5b5ff); }
.stButton>button {
    background:linear-gradient(100deg,#7654d6,#a58cff); color:white;
    border:0; border-radius:12px; font-weight:700; min-height:42px;
}
.stButton>button:hover { border:1px solid #d8ceff; color:white; }
[data-testid="stSidebar"] { background:#100e17; border-right:1px solid #393047; }
[data-testid="stWidgetLabel"] p { color:#ded9e9 !important; }
</style>
""", unsafe_allow_html=True)

# ---------- Simple local data ----------
def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except Exception:
            pass
    return {"profile": {}, "habits": [], "completed": {}, "history": {}}

def save_data():
    DATA_FILE.write_text(json.dumps(st.session_state.data, indent=2))

if "data" not in st.session_state:
    st.session_state.data = load_data()
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

data = st.session_state.data
today = date.today().isoformat()

def make_plan(profile):
    goals = profile.get("goals", [])
    habits = []
    if "Build a steady routine" in goals:
        habits += ["Make your bed or tidy one small area", "Write down your top 3 priorities"]
    if "Feel more confident" in goals:
        habits += ["Write one thing you appreciate about yourself", "Do one small thing you have been putting off"]
    if "Explore personal style" in goals:
        habits += ["Choose an outfit that feels comfortable and like you", "Save one style idea you genuinely like"]
    if "Improve daily organization" in goals:
        habits += ["Spend 5 minutes organizing your space", "Prepare what you need for tomorrow"]
    if "Create a relaxing evening routine" in goals:
        habits += ["Take 10 quiet minutes away from screens", "Set up a comfortable bedtime routine"]
    if "Take better care of myself" in goals:
        habits += ["Drink water with a meal", "Take a short, enjoyable movement break"]
    if not habits:
        habits = ["Write down one priority for today", "Take 10 minutes for an activity you enjoy"]
    return list(dict.fromkeys(habits))[:6]

# ---------- Sidebar navigation ----------
with st.sidebar:
    st.markdown("## ✦ LEVEL UP")
    st.caption("YOUR PERSONAL RESET")
    pages = ["Dashboard", "Intro Quiz", "My Daily Plan", "Progress"]
    for page in pages:
        if st.button(page, key=f"nav_{page}", use_container_width=True):
            st.session_state.page = page
    st.markdown("---")
    st.caption("Small steps. Your pace. Your progress.")

page = st.session_state.page

# ---------- Header ----------
st.markdown('<div class="hero-title">LEVEL UP</div>', unsafe_allow_html=True)
st.markdown('<p class="subtle">Build routines that support the life you want.</p>', unsafe_allow_html=True)

if page == "Dashboard":
    profile = data.get("profile", {})
    completed = data.get("completed", {}).get(today, [])
    habits = data.get("habits", [])
    count = len(completed)
    total = len(habits)
    pct = int(count / total * 100) if total else 0

    left, right = st.columns([1.4, 1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Welcome to your next chapter.")
        st.write("This is your space to set small goals, build helpful habits, and notice your progress. There are no appearance scores here—your progress is based on the actions you choose.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.caption("TODAY'S HABIT PROGRESS")
        st.markdown(f'<div class="metric">{pct}%</div>', unsafe_allow_html=True)
        st.progress(pct / 100 if total else 0)
        st.caption(f"{count} of {total} habits completed")
        st.markdown('</div>', unsafe_allow_html=True)

    st.subheader("Your focus")
    if profile.get("goals"):
        st.write(" · ".join(profile["goals"]))
    else:
        st.info("Start with the Intro Quiz to create a plan that fits your goals.")

    st.subheader("Today's checklist")
    if habits:
        for habit in habits:
            done = habit in completed
            if st.checkbox(habit, value=done, key=f"dash_{habit}"):
                if habit not in completed:
                    completed.append(habit)
            elif habit in completed:
                completed.remove(habit)
        data["completed"][today] = completed
        save_data()
    else:
        st.write("Your daily habits will appear here after you finish the quiz.")
    st.caption("A missed day is just a chance to begin again. You can adjust your plan anytime.")

elif page == "Intro Quiz":
    st.subheader("Let's make a plan that feels realistic.")
    st.write("Answer a few questions. There are no right or wrong answers.")
    with st.form("intro_quiz"):
        nickname = st.text_input("What should we call you? (Optional)", value=data.get("profile", {}).get("nickname", ""))
        confidence = st.select_slider("How confident have you been feeling lately?", options=["Not much", "A little", "Some days", "Pretty confident"])
        routine = st.select_slider("How steady do your daily routines feel?", options=["All over the place", "A little steady", "Mostly steady", "Very steady"])
        sleep = st.selectbox("Which best describes your usual sleep routine?", ["It changes a lot", "I have a rough bedtime", "I usually keep a routine", "I'd like help making a routine"])
        time_available = st.selectbox("How much time would you like your daily plan to take?", ["5 minutes", "10 minutes", "15 minutes", "20 minutes"])
        goals = st.multiselect(
            "What would you like to focus on?",
            ["Build a steady routine", "Feel more confident", "Explore personal style",
             "Improve daily organization", "Create a relaxing evening routine", "Take better care of myself"],
            default=data.get("profile", {}).get("goals", [])
        )
        style_notes = st.text_area("Anything else you'd like your plan to consider? (Optional)", max_chars=300)
        submitted = st.form_submit_button("Create my plan ✦", use_container_width=True)

    st.markdown("#### Optional profile photo")
    st.caption("You can add a photo as a personal profile image. LEVEL UP does not analyze faces or rate appearance.")
    photo = st.file_uploader("Upload a profile photo (optional)", type=["png", "jpg", "jpeg"])
    if photo:
        try:
            img = Image.open(photo)
            img.thumbnail((420, 420))
            st.image(img, caption="Your optional profile photo", width=220)
        except Exception:
            st.warning("That image could not be opened. Try another image.")

    if submitted:
        profile = {
            "nickname": nickname.strip(),
            "confidence": confidence,
            "routine": routine,
            "sleep": sleep,
            "time_available": time_available,
            "goals": goals,
            "style_notes": style_notes.strip()
        }
        data["profile"] = profile
        data["habits"] = make_plan(profile)
        data["completed"].setdefault(today, [])
        save_data()
        st.success("Your plan is ready. Open My Daily Plan to see your habits.")

elif page == "My Daily Plan":
    st.subheader("Your personalized daily plan")
    profile = data.get("profile", {})
    habits = data.get("habits", [])
    if not habits:
        st.info("Complete the Intro Quiz first to build your plan.")
    else:
        st.write(f"Designed to take about **{profile.get('time_available', '10 minutes')}**.")
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.write("Keep it flexible. You can check off what you complete and come back to the rest later.")
        completed = data["completed"].setdefault(today, [])
        for i, habit in enumerate(habits):
            checked = st.checkbox(habit, value=habit in completed, key=f"plan_{today}_{i}")
            if checked and habit not in completed:
                completed.append(habit)
            elif not checked and habit in completed:
                completed.remove(habit)
        data["completed"][today] = completed
        save_data()
        st.markdown('</div>', unsafe_allow_html=True)
        if st.button("Refresh my plan from quiz answers"):
            data["habits"] = make_plan(profile)
            save_data()
            st.rerun()

elif page == "Progress":
    st.subheader("Your progress, measured by your actions")
    habits = data.get("habits", [])
    completed_map = data.get("completed", {})
    total_done = sum(len(v) for v in completed_map.values())
    active_days = sum(1 for v in completed_map.values() if v)
    today_done = len(completed_map.get(today, []))
    c1, c2, c3 = st.columns(3)
    c1.metric("Habits completed", total_done)
    c2.metric("Days you checked in", active_days)
    c3.metric("Completed today", today_done)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.write("### Recent check-ins")
    recent_dates = sorted(completed_map.keys(), reverse=True)[:7]
    if recent_dates:
        for day in recent_dates:
            done = len(completed_map.get(day, []))
            st.write(f"**{day}** — {done} habit(s) completed")
            st.progress(min(done / max(len(habits), 1), 1.0))
    else:
        st.write("Your check-ins will appear here as you use your daily plan.")
    st.markdown('</div>', unsafe_allow_html=True)
    st.caption("Your progress score reflects checklist completion only—not your face, body, popularity, or worth.")
