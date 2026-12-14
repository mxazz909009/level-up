
import json
from datetime import date
from pathlib import Path

import streamlit as st
from PIL import Image

APP_NAME = "LEVEL UP"
DATA_FILE = Path("level_up_data.json")

st.set_page_config(
    page_title=APP_NAME,
    page_icon="✦",
    layout="wide"
)

# ---------- DARK LUXURY DESIGN ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --purple: #9b7bff;
    --silver: #c9c8d2;
}

.stApp {
    background: radial-gradient(
        ellipse at top right,
        #24183e 0%,
        #111018 42%,
        #09090d 100%
    );
    color: #f4f1fa;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    color: #f6f2ff !important;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 700;
    letter-spacing: 2px;
    background: linear-gradient(90deg, #fff, #bca9ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtle {
    color: #9995a8;
}

.panel {
    background: linear-gradient(
        145deg,
        rgba(35,31,48,.94),
        rgba(19,18,27,.96)
    );
    border: 1px solid rgba(185,166,255,.22);
    border-radius: 18px;
    padding: 20px 22px;
    margin: 8px 0 16px 0;
    box-shadow: 0 10px 30px rgba(0,0,0,.18);
}

.metric {
    font-size: 2rem;
    font-weight: 700;
    color: #c8b7ff;
}

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #7452d6, #c5b5ff);
}

.stButton > button {
    background: linear-gradient(100deg, #7654d6, #a58cff);
    color: white;
    border: 0;
    border-radius: 12px;
    font-weight: 700;
    min-height: 42px;
}

.stButton > button:hover {
    border: 1px solid #d8ceff;
    color: white;
}

[data-testid="stSidebar"] {
    background: #100e17;
    border-right: 1px solid #393047;
}

[data-testid="stWidgetLabel"] p {
    color: #ded9e9 !important;
}
</style>
""", unsafe_allow_html=True)


# ---------- DATA ----------
def load_data():
    default = {
        "profile": {},
        "habits": [],
        "completed": {},
        "glow_completed": {},
        "history": {}
    }

    if DATA_FILE.exists():
        try:
            saved = json.loads(DATA_FILE.read_text())
            for key, value in default.items():
                saved.setdefault(key, value)
            return saved
        except Exception:
            pass

    return default


def save_data():
    DATA_FILE.write_text(
        json.dumps(st.session_state.data, indent=2)
    )


if "data" not in st.session_state:
    st.session_state.data = load_data()

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

data = st.session_state.data
today = date.today().isoformat()


# ---------- PERSONALIZED HABIT PLAN ----------
def make_plan(profile):
    goals = profile.get("goals", [])
    habits = []

    if "Build a steady routine" in goals:
        habits += [
            "Make your bed or tidy one small area",
            "Write down your top 3 priorities"
        ]

    if "Feel more confident" in goals:
        habits += [
            "Write one thing you appreciate about yourself",
            "Do one small thing you have been putting off"
        ]

    if "Explore personal style" in goals:
        habits += [
            "Choose an outfit that feels comfortable and like you",
            "Save one style idea you genuinely like"
        ]

    if "Improve daily organization" in goals:
        habits += [
            "Spend 5 minutes organizing your space",
            "Prepare what you need for tomorrow"
        ]

    if "Create a relaxing evening routine" in goals:
        habits += [
            "Take 10 quiet minutes away from screens",
            "Set up a comfortable bedtime routine"
        ]

    if "Take better care of myself" in goals:
        habits += [
            "Drink water with a meal",
            "Take a short, enjoyable movement break"
        ]

    if not habits:
        habits = [
            "Write down one priority for today",
            "Take 10 minutes for an activity you enjoy"
        ]

    return list(dict.fromkeys(habits))[:6]


# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## ✦ LEVEL UP")
    st.caption("YOUR PERSONAL RESET")

    pages = [
        "Dashboard",
        "Intro Quiz",
        "My Daily Plan",
        "Glow Up Guide",
        "Progress"
    ]

    for item in pages:
        if st.button(
            item,
            key=f"nav_{item}",
            use_container_width=True
        ):
            st.session_state.page = item

    st.markdown("---")
    st.caption("Small steps. Your pace. Your progress.")


page = st.session_state.page


# ---------- HEADER ----------
st.markdown(
    '<div class="hero-title">LEVEL UP</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtle">Build routines that support the life you want.</p>',
    unsafe_allow_html=True
)


# ==================================================
# DASHBOARD
# ==================================================
if page == "Dashboard":

    profile = data.get("profile", {})
    habits = data.get("habits", [])
    completed = data.get("completed", {}).get(today, [])

    count = len(completed)
    total = len(habits)
    pct = int(count / total * 100) if total else 0

    left, right = st.columns([1.4, 1])

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Welcome to your next chapter.")
        st.write(
            "This is your space to set small goals, "
            "build helpful habits, and notice your progress."
        )
        st.write(
            "Your progress is based on your actions, "
            "not your appearance."
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.caption("TODAY'S HABIT PROGRESS")
        st.markdown(
            f'<div class="metric">{pct}%</div>',
            unsafe_allow_html=True
        )
        st.progress(max(0.0, min(1.0, pct / 100)) if total else 0.0)
        st.caption(f"{count} of {total} habits completed")
        st.markdown('</div>', unsafe_allow_html=True)

    st.subheader("Your focus")

    if profile.get("goals"):
        st.write(" · ".join(profile["goals"]))
    else:
        st.info("Start with the Intro Quiz to create your plan.")

    st.subheader("Today's checklist")

    if habits:
        for i, habit in enumerate(habits):
            done = st.checkbox(
                habit,
                value=habit in completed,
                key=f"dashboard_{today}_{i}"
            )

            if done and habit not in completed:
                completed.append(habit)
            elif not done and habit in completed:
                completed.remove(habit)

        data["completed"][today] = completed
        save_data()
    else:
        st.write("Your habits will appear here after your quiz.")

    st.caption(
        "A missed day is just a chance to begin again."
    )


# ==================================================
# INTRO QUIZ
# ==================================================
elif page == "Intro Quiz":

    st.subheader("Let's make a plan that feels realistic.")
    st.write("Answer a few questions. There are no right or wrong answers.")

    old = data.get("profile", {})

    with st.form("intro_quiz"):

        nickname = st.text_input(
            "What should we call you? (Optional)",
            value=old.get("nickname", "")
        )

        confidence = st.select_slider(
            "How confident have you been feeling lately?",
            options=[
                "Not much",
                "A little",
                "Some days",
                "Pretty confident"
            ]
        )

        routine = st.select_slider(
            "How steady do your daily routines feel?",
            options=[
                "All over the place",
                "A little steady",
                "Mostly steady",
                "Very steady"
            ]
        )

        sleep = st.selectbox(
            "Which best describes your sleep routine?",
            [
                "It changes a lot",
                "I have a rough bedtime",
                "I usually keep a routine",
                "I'd like help making a routine"
            ]
        )

        time_available = st.selectbox(
            "How much time would you like your daily plan to take?",
            ["5 minutes", "10 minutes", "15 minutes", "20 minutes"]
        )

        goals = st.multiselect(
            "What would you like to focus on?",
            [
                "Build a steady routine",
                "Feel more confident",
                "Explore personal style",
                "Improve daily organization",
                "Create a relaxing evening routine",
                "Take better care of myself"
            ],
            default=old.get("goals", [])
        )

        style_notes = st.text_area(
            "Anything else you'd like your plan to consider?",
            max_chars=300
        )

        submitted = st.form_submit_button(
            "Create my plan ✦",
            use_container_width=True
        )

    st.divider()
    st.subheader("Optional profile photo")

    st.caption(
        "Your photo is only used as a profile image. "
        "LEVEL UP does not analyze faces or rate appearance."
    )

    photo = st.file_uploader(
        "Upload a profile photo",
        type=["png", "jpg", "jpeg"]
    )

    if photo:
        try:
            img = Image.open(photo)
            img.thumbnail((420, 420))
            st.image(img, width=220)
        except Exception:
            st.warning("Please try another image.")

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

        st.success("Your personalized plan is ready!")


# ==================================================
# MY DAILY PLAN
# ==================================================
elif page == "My Daily Plan":

    st.subheader("Your personalized daily plan")

    profile = data.get("profile", {})
    habits = data.get("habits", [])

    if not habits:
        st.info("Complete the Intro Quiz first.")
    else:

        st.write(
            f"Designed to take about "
            f"**{profile.get('time_available', '10 minutes')}**."
        )

        completed = data["completed"].setdefault(today, [])

        st.markdown('<div class="panel">', unsafe_allow_html=True)

        for i, habit in enumerate(habits):

            checked = st.checkbox(
                habit,
                value=habit in completed,
                key=f"plan_{today}_{i}"
            )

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


# ==================================================
# GLOW UP GUIDE
# ==================================================
elif page == "Glow Up Guide":

    st.subheader("✦ Your Personal Glow Up Guide")

    st.write(
        "A place for skincare, haircare, hygiene, "
        "personal style, and everyday self-care."
    )

    st.markdown("## 🧴 Skincare Routine Builder")

    st.caption(
        "Boys and girls can use the same basic skincare principles. "
        "Choose products based on your skin, not your gender."
    )

    skin_type = st.selectbox(
        "How would you describe your skin?",
        [
            "Not sure",
            "Normal",
            "Oily",
            "Dry",
            "Combination",
            "Sensitive"
        ]
    )

    skin_concern = st.selectbox(
        "What would you like help with?",
        [
            "Basic skincare",
            "Occasional breakouts",
            "Dryness",
            "Oily skin",
            "Redness or sensitivity"
        ]
    )

    st.markdown("### ☀️ Your Morning Routine")

    morning_steps = [
        "Gently wash your face or rinse with water",
        "Apply a gentle moisturizer",
        "Apply broad-spectrum SPF 30+ sunscreen"
    ]

    for i, step in enumerate(morning_steps):
        st.checkbox(
            step,
            key=f"skin_morning_{today}_{i}"
        )

    st.markdown("### 🌙 Your Evening Routine")

    evening_steps = [
        "Gently wash your face",
        "Apply a gentle moisturizer",
        "Avoid picking or squeezing spots",
        "Use a clean pillowcase regularly"
    ]

    for i, step in enumerate(evening_steps):
        st.checkbox(
            step,
            key=f"skin_evening_{today}_{i}"
        )

    st.markdown("### ✦ Your Personalized Skin Tips")

    if skin_type == "Oily":
        st.info(
            "Try a lightweight, non-comedogenic moisturizer. "
            "Avoid harsh scrubbing."
        )

    elif skin_type == "Dry":
        st.info(
            "Use a gentle cleanser and a moisturizer "
            "that helps keep skin hydrated."
        )

    elif skin_type == "Combination":
        st.info(
            "Use gentle products and moisturize all areas "
            "of your face."
        )

    elif skin_type == "Sensitive":
        st.info(
            "Choose fragrance-free products. "
            "Introduce new products one at a time."
        )

    elif skin_type == "Normal":
        st.info(
            "Keep your routine simple with gentle cleansing, "
            "moisturizing, and sunscreen."
        )

    else:
        st.info(
            "Start with a simple routine. "
            "You can learn your skin type over time."
        )

    if skin_concern == "Occasional breakouts":
        st.write(
            "Avoid picking spots. Choose non-comedogenic products. "
            "If acne is persistent or painful, ask a healthcare professional."
        )

    elif skin_concern == "Redness or sensitivity":
        st.write(
            "Keep products simple and fragrance-free. "
            "Stop using anything that causes irritation."
        )

    elif skin_concern == "Dryness":
        st.write(
            "Use lukewarm water and a gentle moisturizer. "
            "Avoid harsh exfoliation."
        )

    st.caption(
        "Patch-test new products when appropriate. "
        "Stop using products that cause irritation. "
        "A dermatologist or healthcare professional can help "
        "with persistent skin problems."
    )

    st.divider()

    # HAIRCARE
    st.markdown("## 💇 Haircare")

    hair_type = st.selectbox(
        "What is your hair type?",
        [
            "Straight",
            "Wavy",
            "Curly",
            "Coily",
            "Not sure"
        ]
    )

    hair_goals = st.multiselect(
        "What haircare help are you interested in?",
        [
            "Keeping hair clean",
            "Reducing dryness",
            "Managing tangles",
            "Finding a simple routine",
            "Learning about protective styles"
        ]
    )

    st.markdown("### Your Haircare Basics")

    if hair_type == "Straight":
        st.write(
            "Use a shampoo that suits your scalp. "
            "Condition the lengths when needed."
        )

    elif hair_type == "Wavy":
        st.write(
            "Try gentle conditioning and avoid rough towel drying."
        )

    elif hair_type == "Curly":
        st.write(
            "Condition regularly, detangle gently, "
            "and use products that work for your hair."
        )

    elif hair_type == "Coily":
        st.write(
            "Gentle detangling and regular conditioning "
            "can help care for coily hair."
        )

    else:
        st.write(
            "Start with gentle washing and conditioning. "
            "Notice what works comfortably for your hair."
        )

    if hair_goals:
        st.write("Your selected interests: " + ", ".join(hair_goals))

    st.divider()

    # HYGIENE
    st.markdown("## 🫧 Everyday Hygiene")

    hygiene_steps = [
        "Brush your teeth in the morning",
        "Brush your teeth before bed",
        "Wear clean clothes",
        "Wash your hands regularly",
        "Keep your nails clean",
        "Change towels and pillowcases regularly",
        "Shower or wash as needed",
        "Use deodorant if you want or need it"
    ]

    hygiene_done = data["glow_completed"].setdefault(today, [])

    for i, step in enumerate(hygiene_steps):

        checked = st.checkbox(
            step,
            value=step in hygiene_done,
            key=f"hygiene_{today}_{i}"
        )

        if checked and step not in hygiene_done:
            hygiene_done.append(step)
        elif not checked and step in hygiene_done:
            hygiene_done.remove(step)

    data["glow_completed"][today] = hygiene_done
    save_data()

    st.divider()

    # PERSONAL STYLE
    st.markdown("## 👕 Personal Style")

    style_goal = st.selectbox(
        "Which style would you like to explore?",
        [
            "Not sure yet",
            "Casual",
            "Sporty",
            "Streetwear",
            "Classic",
            "Minimalist"
        ]
    )

    style_advice = {
        "Not sure yet": "Explore different outfits and notice what feels like you.",
        "Casual": "Try comfortable everyday pieces that are easy to combine.",
        "Sporty": "Explore athletic-inspired clothing and comfortable layers.",
        "Streetwear": "Experiment with graphic tees, sneakers, and relaxed layers.",
        "Classic": "Try simple pieces and combinations that work for different occasions.",
        "Minimalist": "Explore simple colors and versatile clothing combinations."
    }

    st.info(style_advice[style_goal])

    st.caption(
        "There is no one correct style. Choose clothes "
        "that feel comfortable and express your personality."
    )

    st.divider()

    # SELF CARE
    st.markdown("## ✦ Daily Self-Care")

    self_care_steps = [
        "Drink water throughout the day",
        "Eat regular, balanced meals",
        "Get enough sleep",
        "Spend time doing something you enjoy",
        "Take a break when you need one",
        "Say something encouraging to yourself"
    ]

    for i, step in enumerate(self_care_steps):
        st.checkbox(
            step,
            key=f"selfcare_{today}_{i}"
        )

    st.success(
        "Your glow-up is about building healthy habits "
        "at your own pace. Small steps count!"
    )


# ==================================================
# PROGRESS
# ==================================================
elif page == "Progress":

    st.subheader("Your progress, measured by your actions")

    habits = data.get("habits", [])
    completed_map = data.get("completed", {})

    total_done = sum(
        len(v) for v in completed_map.values()
    )

    active_days = sum(
        1 for v in completed_map.values() if v
    )

    today_done = len(
        completed_map.get(today, [])
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Habits completed", total_done)
    c2.metric("Days you checked in", active_days)
    c3.metric("Completed today", today_done)

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.write("### Recent check-ins")

    recent_dates = sorted(
        completed_map.keys(),
        reverse=True
    )[:7]

    if recent_dates:

        for day in recent_dates:

            done = len(completed_map.get(day, []))

            st.write(
                f"**{day}** — {done} habit(s) completed"
            )

            st.progress(
                min(done / max(len(habits), 1), 1.0)
            )

    else:
        st.write(
            "Your check-ins will appear here "
            "as you use your daily plan."
        )

    st.markdown('</div>', unsafe_allow_html=True)

    glow_count = sum(
        len(v) for v in data.get("glow_completed", {}).values()
    )

    st.metric("Hygiene checklist items completed", glow_count)

    st.caption(
        "Your progress reflects checklist completion only. "
        "It does not measure your face, body, popularity, or worth."
    )
