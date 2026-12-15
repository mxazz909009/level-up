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
    try:
        result = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": user_prompt},
            ],
            max_completion_tokens=max_tokens,
        )
        return (result.choices[0].message.content or "").strip()
    except Exception as exc:
        return f"AI couldn't respond right now. Check your Groq setup and try again. ({type(exc).__name__})"


def ask_chat(history, instructions, max_tokens=350):
    client = get_client()
    if client is None:
        return "AI is not connected yet. Check Streamlit → Manage app → Settings → Secrets for GROQ_API_KEY. Keep your key private."
    try:
        result = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "system", "content": instructions}] + history[-12:],
            max_completion_tokens=max_tokens,
        )
        return (result.choices[0].message.content or "I couldn't make a reply just now.").strip()
    except Exception as exc:
        return f"Sorry, the AI couldn't respond. Please try again. ({type(exc).__name__})"


# ---------------- HELPERS ----------------
def hero(title, subtitle, show_motto=False):
    motto_html = f'<div class="motto">{MOTTO}</div>' if show_motto else ""
    st.markdown(
        f'<div class="hero"><div class="kicker">YOUR PERSONAL GROWTH SPACE</div>'
        f'<div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div>{motto_html}</div>',
        unsafe_allow_html=True,
    )


def tile(icon, title, subtitle):
    st.markdown(
        f'<div class="tile"><div class="tile-icon">{icon}</div>'
        f'<div class="tile-title">{title}</div><div class="tile-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


def today_completed():
    return st.session_state.completed.get(today_key, [])


def current_tasks():
    return st.session_state.daily_tasks


def progress_counts():
    tasks = current_tasks()
    done = len([t for t in tasks if t in today_completed()])
    return done, len(tasks)


def add_reward(reward_key, coins, xp):
    if reward_key in st.session_state.awarded:
        return False
    st.session_state.awarded[reward_key] = True
    st.session_state.coins += coins
    st.session_state.xp += xp
    st.session_state.all_time_completions += 1
    new_level = 1 + st.session_state.xp // 250
    st.session_state.level = int(new_level)
    return True


def toggle_task(task, checked):
    completed = today_completed().copy()
    reward_key = f"{today_key}::{task}"
    if checked and task not in completed:
        completed.append(task)
        st.session_state.completed[today_key] = completed
        record_active_day()
        if add_reward(reward_key, 25, 15):
            st.toast("Task complete! +25 coins · +15 XP", icon="🪙")
    elif not checked and task in completed:
        completed.remove(task)
        st.session_state.completed[today_key] = completed
        # A completed task's reward is not taken away if it is unchecked later.
    if current_tasks() and all(t in today_completed() for t in current_tasks()):
        bonus_key = f"{today_key}::daily_bonus"
        if add_reward(bonus_key, 50, 30):
            st.toast("Daily missions complete! +50 bonus coins", icon="🏆")


def generate_personal_tasks():
    goals = ", ".join(st.session_state.profile_goals) or "build a balanced routine"
    name = st.session_state.profile_name or "there"
    prompt = (
        f"Create exactly 5 short, realistic daily missions for {name}. Their goals: {goals}. "
        f"Main focus: {st.session_state.profile_focus}. Routine: {st.session_state.profile_routine}. "
        f"Available time: {st.session_state.profile_minutes}. "
        "Return ONLY five plain-text task lines, no numbering, no markdown, no explanations. "
        "Make them varied, age-appropriate, safe, low-pressure, and possible to do in an ordinary day. "
        "Do not make appearance, weight, calorie, or expensive-product goals."
    )
    answer = ask_ai(
        "You create supportive personalized daily missions for a teen-friendly personal growth app. "
        "Be inclusive, practical, and never shame users. Avoid medical, dieting, or appearance-pressure advice.",
        prompt,
        350,
    )
    if answer and not answer.startswith("AI couldn't"):
        tasks = [line.strip(" -*•\t0123456789.)") for line in answer.splitlines() if line.strip()]
        tasks = [t for t in tasks if len(t) > 3][:5]
        if len(tasks) >= 3:
            return tasks[:5]
    # Reliable offline fallback based on chosen goals.
    fallback = []
    for goal in st.session_state.profile_goals:
        mapping = {
            "Build confidence": "Do one small thing that helps you feel more confident",
            "Improve fitness": "Choose an enjoyable movement break",
            "Improve style": "Plan an outfit that feels like you",
            "Build social skills": "Start or practice one friendly conversation",
            "Create better habits": "Complete one small task you've been putting off",
            "Improve organization": "Tidy one small area for 5 minutes",
            "Learn new skills": "Spend 10 minutes learning something interesting",
            "Feel more balanced": "Take a screen break and do something relaxing",
        }
        if goal in mapping:
            fallback.append(mapping[goal])
    base = fallback + [
        "Drink water regularly throughout the day",
        "Get some fresh air or a comfortable movement break",
        "Prepare one small thing for tomorrow",
    ]
    unique = list(dict.fromkeys(base))
    return unique[:5]


def ensure_tasks():
    if not st.session_state.daily_tasks and st.session_state.quiz_done:
        st.session_state.daily_tasks = generate_personal_tasks()
        st.session_state.last_task_generation = today_key


def show_chat(history, empty_text):
    if not history:
        st.caption(empty_text)
    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def avatar_preview():
    skin = {"Warm": "🟤", "Light": "🟡", "Medium": "🟠", "Deep": "🟫"}.get(st.session_state.avatar_skin, "🟠")
    hair = {"Curly": "〰️", "Wavy": "🌊", "Straight": "➖", "Short": "✂️", "Long": "💇"}.get(st.session_state.avatar_hair, "〰️")
    return f"🧑 {hair} {skin}"


def safe_list_add(items, value):
    if value and value not in items:
        items.append(value)


# ---------------- LEVEL UP ACADEMY CONTENT ----------------
ACADEMY_PATHS = {
    "Confidence": [
        ("Discover Your Strengths", "Notice skills, interests, and qualities you value in yourself.", "Write down three things you enjoy or feel proud of.", "Which strength would you like to use more often?"),
        ("Speak With Confidence", "Confidence is not about being loud. It is about expressing your thoughts clearly and respectfully.", "Practice sharing one opinion about a topic you enjoy.", "What made it easier or harder to speak up?"),
        ("Starting Conversations", "Good conversations can begin with simple questions and genuine curiosity.", "Think of one friendly question you could ask someone new.", "What kind of question feels natural to you?"),
        ("Handling Awkward Moments", "Small pauses and misunderstandings happen to everyone. You can take a breath and continue.", "Practice a simple reset phrase, such as ‘Anyway, what were you saying?’", "What helps you feel comfortable when a moment gets awkward?"),
        ("Speaking Up", "You can disagree or set a boundary while still being respectful.", "Write one calm sentence that expresses a preference or boundary.", "When might you want to use that sentence?"),
        ("Your Confidence Challenge", "Bring together what you practiced and choose a manageable next step.", "Choose one small, realistic action that lets you express yourself.", "What did you learn about your own confidence?"),
    ],
    "Social Skills": [
        ("Be a Good Listener", "Listening means giving someone attention and asking thoughtful follow-up questions.", "Practice asking one follow-up question in a conversation.", "What did you learn by listening closely?"),
        ("Start a Conversation", "A greeting and a question about a shared situation are often enough to begin.", "Think of two simple conversation starters for school, work, or a group activity.", "Which starter feels most like you?"),
        ("Keep It Going", "A balanced conversation makes room for both people to share.", "Practice sharing something small and then asking the other person a question.", "How can you tell when someone wants to keep chatting?"),
        ("Respect Boundaries", "Healthy social skills include noticing comfort levels and accepting a no.", "Think of a kind response when someone is busy or declines an invitation.", "Why is respecting someone's answer important?"),
        ("Build Connections", "Friendships grow through shared interests, reliability, and kindness over time.", "Identify one shared interest you could use to connect with someone.", "What makes you feel included?"),
        ("Your Social Skills Challenge", "Use your skills in a low-pressure interaction.", "Have a friendly conversation or practice one with someone you trust.", "What would you like to practice next?"),
    ],
    "Productivity": [
        ("Know Your Priorities", "A priority is something important to give attention to, not a reason to do everything at once.", "Choose one task that would make today feel more manageable.", "Why did you choose that task?"),
        ("Break It Down", "Large tasks become easier to approach when divided into smaller steps.", "Break one task into three small actions.", "Which step feels easiest to begin?"),
        ("Plan Your Time", "A flexible plan can help you make room for responsibilities and breaks.", "Choose a time window for one task and one break.", "Did your plan feel realistic?"),
        ("Reduce Distractions", "Changing your environment can make it easier to focus.", "Choose one small distraction to put aside for a short work session.", "What helped you concentrate?"),
        ("Build a Routine", "A routine works best when it fits your real life and can adapt when plans change.", "Choose one small habit to attach to something you already do.", "What might make this routine easier to keep?"),
        ("Your Productivity Challenge", "Use planning and small steps to make progress on something that matters.", "Complete one small step from a task you have been putting off.", "What strategy will you use again?"),
    ],
    "Leadership": [
        ("Take Responsibility", "Leadership starts with following through on manageable commitments.", "Choose one commitment you can complete today.", "How did following through feel?"),
        ("Work as a Team", "Good teamwork includes sharing ideas and making room for other people.", "Think of one way to help a group work smoothly.", "What makes a team feel supportive?"),
        ("Make Thoughtful Decisions", "You can pause, consider options, and think about who may be affected.", "Compare two options for a small decision.", "What mattered most in your choice?"),
        ("Give Helpful Feedback", "Useful feedback is specific, kind, and focused on the work rather than someone's worth.", "Write one encouraging and specific piece of feedback.", "How can feedback be both honest and respectful?"),
        ("Support Others", "Leadership can mean noticing what others need and offering appropriate help.", "Think of one practical way to support a teammate or friend.", "What does supportive leadership look like to you?"),
        ("Your Leadership Challenge", "Bring your skills together in a small group or shared task.", "Take responsibility for one manageable part of a group activity.", "What kind of leader do you want to be?"),
    ],
    "Creativity": [
        ("Collect Ideas", "Ideas can come from questions, observations, and things you enjoy.", "Write down five ideas without judging them.", "Which idea would you like to explore?"),
        ("Try a New Angle", "Creativity grows when you consider more than one possible approach.", "Think of three different ways to solve a small everyday problem.", "Which approach surprised you?"),
        ("Make a First Draft", "A first attempt does not need to be perfect; it gives you something to improve.", "Create a rough sketch, outline, or first version of an idea.", "What would you change next time?"),
        ("Learn From Feedback", "Feedback can offer new perspectives while you decide what is useful.", "Ask someone you trust for one helpful suggestion on a project.", "Which suggestion might you try?"),
        ("Keep Experimenting", "Trying different methods helps you discover what works for you.", "Experiment with a new technique or format.", "What did experimenting teach you?"),
        ("Your Creativity Challenge", "Turn one idea into a small finished project or shareable draft.", "Spend a little time completing a creative idea.", "What are you proud of in the process?"),
    ],
    "Fitness & Wellness": [
        ("Find Movement You Enjoy", "Movement can support energy, coordination, and mood. It should feel comfortable and flexible.", "Choose a movement activity you genuinely enjoy.", "What kind of movement feels good for you?"),
        ("Understand Recovery", "Rest, sleep, and breaks are important parts of a balanced routine.", "Plan a comfortable break or rest period into your day.", "How can you tell when you need a break?"),
        ("Build Consistency", "Small, flexible routines are often easier to maintain than all-or-nothing plans.", "Choose a realistic movement or wellness habit for this week.", "What could help it fit your schedule?"),
        ("Notice Your Energy", "Pay attention to how activities and routines affect your energy and comfort.", "Take a moment to notice what helps you feel refreshed.", "What did you notice?"),
        ("Balance Your Routine", "A balanced routine makes room for movement, food, sleep, fun, and responsibilities.", "Choose one supportive habit to make a little easier this week.", "What does balance mean in your everyday life?"),
        ("Your Wellness Challenge", "Choose a gentle, personal next step that supports your wellbeing.", "Plan one enjoyable activity and one opportunity to rest.", "What would you like to keep doing?"),
    ],
}


def record_active_day():
    days = st.session_state.active_days
    if today_key not in days:
        days.append(today_key)
        days.sort()
    streak = current_streak()
    milestone_rewards = {3: 30, 7: 75, 14: 150, 30: 300}
    if streak in milestone_rewards:
        reward_key = f"streak_milestone_{streak}"
        if reward_key not in st.session_state.awarded:
            st.session_state.awarded[reward_key] = True
            st.session_state.coins += milestone_rewards[streak]
            st.session_state.xp += milestone_rewards[streak] // 2
            st.session_state.level = 1 + st.session_state.xp // 250
            st.toast(f"{streak}-day streak milestone · +{milestone_rewards[streak]} coins", icon="🔥")


def current_streak():
    days = set(st.session_state.active_days)
    if today_key not in days:
        return 0
    count = 0
    cursor = date.today()
    while cursor.isoformat() in days:
        count += 1
        from datetime import timedelta
        cursor -= timedelta(days=1)
    return count


def earned_badges():
    total = st.session_state.all_time_completions
    streak = current_streak()
    completed_lessons = sum(len(v) for v in st.session_state.academy_completed.values())
    badges = [
        ("First Step", "Complete your first mission", total >= 1),
        ("Getting Started", "Complete 10 missions", total >= 10),
        ("Consistency", "Complete missions on 3 different days", len(st.session_state.active_days) >= 3),
        ("One Week of Progress", "Reach a 7-day streak", streak >= 7),
        ("Curious Mind", "Complete your first Academy lesson", completed_lessons >= 1),
        ("Learning in Motion", "Complete 10 Academy lessons", completed_lessons >= 10),
    ]
    return badges


# ---------------- NAVIGATION ----------------
NAV = [
    "Home", "My Goals & Quiz", "Daily Missions", "Academy", "Goal Roadmap",
    "Progress", "Weekly Report", "Daily Journal", "Focus Mode", "Style Board",
    "My Avatar", "Avatar Shop", "Friends & Challenges",
    "Haircare Advisor", "Skincare & Hygiene", "Fitness",
    "Smart Snacks", "Fragrance Finder", "Texting AI", "Conversation Practice",
]
with st.sidebar:
    st.markdown("## 💜 LEVEL UP")
    st.caption(MOTTO)
    st.markdown(f"**Level {st.session_state.level}**  ·  🪙 {st.session_state.coins} coins")
    chosen = st.radio(
        "YOUR SPACE",
        NAV,
        index=NAV.index(st.session_state.page) if st.session_state.page in NAV else 0,
    )
    st.session_state.page = chosen
    st.divider()
    st.caption("Your journey, your pace.")

# ---------------- HOME ----------------
if st.session_state.page == "Home":
    display_name = st.session_state.profile_name.strip()
    hero(f"Welcome{' back' if display_name else ''}{', ' + display_name if display_name else ''}.",
         "Your goals. Your routine. Your next level.", show_motto=True)

    if not st.session_state.quiz_done:
        st.info("Start with your personal setup so LEVEL UP can build goals and daily missions around you.")
        if st.button("Build my personal LEVEL UP plan", use_container_width=True):
            st.session_state.page = "My Goals & Quiz"
            st.rerun()
    else:
        ensure_tasks()
        done, total = progress_counts()
        all_done = st.session_state.all_time_completions
        c1, c2, c3 = st.columns(3)
        c1.metric("Today's missions", f"{done}/{total}")
        c2.metric("All-time tasks completed", all_done)
        c3.metric("Current streak", f"{current_streak()} days")
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Today's progress**")
        st.progress(done / total if total else 0.0)
        st.caption(f"{done} of {total} personalized missions completed today.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.subheader("Your current goals")
        st.write(" · ".join(st.session_state.profile_goals))
        st.subheader("Your workspace")
        cards = [
            ("🎯", "Daily Missions", "Your personal checklist", "Daily Missions"),
            ("🧑", "My Avatar", "Customize your character", "My Avatar"),
            ("🛍️", "Avatar Shop", "Spend coins on items", "Avatar Shop"),
            ("🤝", "Friends", "Challenges and encouragement", "Friends & Challenges"),
            ("📚", "Academy", "Learn practical life skills", "Academy"),
            ("🗺️", "Goal Roadmap", "Break goals into milestones", "Goal Roadmap"),
        ]
        cols = st.columns(2)
        for idx, (ic, title, sub, page) in enumerate(cards):
            with cols[idx % 2]:
                tile(ic, title, sub)
                if st.button(f"Open {title}", key=f"home_{page}", use_container_width=True):
                    st.session_state.page = page
                    st.rerun()
        st.caption("You don't need to do everything today. Choose one useful next step.")

# ---------------- PROFILE / QUIZ ----------------
elif st.session_state.page == "My Goals & Quiz":
    hero("Let's make LEVEL UP yours.", "Your answers help shape your goals, daily missions, and recommendations.")
    with st.form("profile_form"):
        name = st.text_input("What should we call you?", value=st.session_state.profile_name, max_chars=30)
        gender = st.selectbox(
            "How do you describe your gender? (Optional)",
            ["Prefer not to say", "Male", "Female", "Non-binary", "Another identity"],
            index=["Prefer not to say", "Male", "Female", "Non-binary", "Another identity"].index(st.session_state.profile_gender)
            if st.session_state.profile_gender in ["Prefer not to say", "Male", "Female", "Non-binary", "Another identity"] else 0,
        )
        goal_options = [
            "Build confidence", "Improve fitness", "Improve style", "Build social skills",
            "Create better habits", "Improve organization", "Learn new skills", "Feel more balanced",
        ]
        goals = st.multiselect("What would you like to work on?", goal_options, default=st.session_state.profile_goals)
        focus = st.selectbox(
            "What would you like to focus on first?",
            ["Build a balanced routine", "Confidence", "Fitness and movement", "Style and self-care",
             "Social skills", "Organization and productivity", "Learning something new"],
        )
        routine = st.selectbox(
            "Which best describes your current routine?",
            ["I have a steady routine", "I have a few habits", "I'm still figuring things out", "I'm starting fresh"],
        )
        minutes = st.selectbox("How much time would you like daily missions to take?", ["5–10 minutes", "15–30 minutes", "30–45 minutes", "Flexible"])
        submitted = st.form_submit_button("Save my personal plan", use_container_width=True)
    if submitted:
        st.session_state.profile_name = name.strip()
        st.session_state.profile_gender = gender
        st.session_state.profile_goals = goals or ["Create better habits"]
        st.session_state.profile_focus = focus
        st.session_state.profile_routine = routine
        st.session_state.profile_minutes = minutes
        st.session_state.quiz_done = True
        st.session_state.daily_tasks = generate_personal_tasks()
        st.session_state.last_task_generation = today_key
        st.success("Your personal plan is ready!")
        st.rerun()
    if st.session_state.quiz_done:
        st.caption("You can update these answers whenever your goals change.")

# ---------------- DAILY MISSIONS ----------------
elif st.session_state.page == "Daily Missions":
    hero("Your daily missions.", "A checklist shaped around your goals. Edit it whenever you need.")
    if not st.session_state.quiz_done:
        st.info("Complete the personal setup first.")
        if st.button("Go to personal setup"):
            st.session_state.page = "My Goals & Quiz"
            st.rerun()
    else:
        ensure_tasks()
        with st.expander("Customize today's missions"):
            new_task = st.text_input("Add a mission", key="new_daily_task")
            if st.button("Add mission"):
                if new_task.strip() and new_task.strip() not in st.session_state.daily_tasks:
                    st.session_state.daily_tasks.append(new_task.strip())
                    st.rerun()
            remove_task = st.selectbox("Remove a mission", ["Choose a mission"] + st.session_state.daily_tasks)
            if st.button("Remove selected mission") and remove_task != "Choose a mission":
                st.session_state.daily_tasks.remove(remove_task)
                st.rerun()
            if st.button("Create a fresh set of missions with AI"):
                st.session_state.daily_tasks = generate_personal_tasks()
                st.rerun()
        done, total = progress_counts()
        st.metric("Today's progress", f"{done}/{total}")
        st.progress(done / total if total else 0.0)
        if not st.session_state.daily_tasks:
            st.info("Add your first mission above.")
        for i, task in enumerate(st.session_state.daily_tasks):
            key = f"mission_{today_key}_{i}_{task}"
            is_checked = task in today_completed()
            value = st.checkbox(task, value=is_checked, key=key)
            if value != is_checked:
                toggle_task(task, value)
                st.rerun()
        st.caption("Each mission earns coins once when first completed. Unchecking it won't remove earned rewards.")

# ---------------- ACADEMY ----------------
elif st.session_state.page == "Academy":
    hero("LEVEL UP Academy.", "Short lessons. Practical challenges. Real-world growth.")
    st.caption("Choose a pathway and work through its lessons in order. Each lesson is designed to take about 5 minutes.")
    path_names = list(ACADEMY_PATHS.keys())
    selected_path = st.selectbox("Choose your learning path", path_names, key="academy_path_select")
    lessons = ACADEMY_PATHS[selected_path]
    completed_ids = st.session_state.academy_completed.setdefault(selected_path, [])
    next_index = len(completed_ids)
    path_done = min(len(completed_ids), len(lessons))
    st.progress(path_done / len(lessons))
    st.caption(f"{path_done} of {len(lessons)} lessons completed")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    for idx, (lesson, description, practice, reflect) in enumerate(lessons):
        if idx < path_done:
            status = "✓ Completed"
        elif idx == next_index:
            status = "NEXT LESSON"
        else:
            status = "Complete the previous lesson to unlock"
        with st.expander(f"{'✓' if idx < path_done else '○' if idx == next_index else '🔒'}  {idx + 1}. {lesson}  ·  {status}", expanded=(idx == next_index)):
            st.write(description)
            if idx <= next_index:
                st.markdown("**PRACTICE**")
                st.write(practice)
                st.markdown("**REFLECT**")
                st.write(reflect)
                reflection_key = f"academy_reflect_{selected_path}_{idx}"
                reflection = st.text_area("Your reflection (optional)", key=reflection_key, height=75)
                if idx == next_index:
                    if st.button("Mark lesson complete", key=f"academy_complete_{selected_path}_{idx}"):
                        completed_ids.append(idx)
                        st.session_state.xp += 20
                        st.session_state.coins += 10
                        st.session_state.level = 1 + st.session_state.xp // 250
                        st.toast("Lesson completed · +20 XP · +10 coins", icon="✨")
                        st.rerun()
            else:
                st.caption("This lesson will open after you complete the one above it.")
    st.markdown('</div>', unsafe_allow_html=True)
    if path_done == len(lessons):
        st.success(f"You've completed the {selected_path} pathway. You can revisit lessons any time.")

# ---------------- GOAL ROADMAP ----------------
elif st.session_state.page == "Goal Roadmap":
    hero("Your goal roadmap.", "Turn something you want to do into small, manageable milestones.")
    with st.form("roadmap_add_form", clear_on_submit=True):
        goal_title = st.text_input("What goal would you like to work toward?", placeholder="Example: Learn basic guitar")
        milestone_text = st.text_area("Add milestones, one per line", placeholder="Find beginner resources\nPractice a little\nLearn one simple song", height=100)
        add_goal = st.form_submit_button("Add to my roadmap")
    if add_goal and goal_title.strip():
        milestones = [x.strip() for x in milestone_text.splitlines() if x.strip()]
        if not milestones:
            milestones = ["Choose a first small step", "Practice consistently", "Review what I've learned"]
        st.session_state.roadmap_goals.append({"title": goal_title.strip(), "milestones": milestones, "done": []})
        st.rerun()
    if not st.session_state.roadmap_goals:
        st.info("Your roadmap is empty for now. Add a goal above and break it into a few small steps.")
    for gi, goal in enumerate(st.session_state.roadmap_goals):
        with st.container(border=True):
            st.subheader(goal["title"])
            total_m = len(goal["milestones"])
            st.progress(len(goal["done"]) / total_m if total_m else 0)
            st.caption(f"{len(goal['done'])} of {total_m} milestones complete")
            for mi, milestone in enumerate(goal["milestones"]):
                checked = st.checkbox(milestone, value=mi in goal["done"], key=f"roadmap_{gi}_{mi}")
                if checked and mi not in goal["done"]:
                    goal["done"].append(mi)
                    st.session_state.xp += 10
                    st.session_state.level = 1 + st.session_state.xp // 250
                    st.rerun()
                elif not checked and mi in goal["done"]:
                    goal["done"].remove(mi)
                    st.rerun()

# ---------------- DAILY JOURNAL ----------------
elif st.session_state.page == "Daily Journal":
    hero("Daily journal.", "A few quiet minutes to notice what went well and what you learned.")
    existing = st.session_state.journal_entries.get(today_key, {})
    with st.form("journal_form"):
        went_well = st.text_area("What went well today?", value=existing.get("went_well", ""), height=90)
        learned = st.text_area("What did you learn or notice?", value=existing.get("learned", ""), height=90)
        tomorrow = st.text_area("One thing you'd like to try tomorrow (optional)", value=existing.get("tomorrow", ""), height=75)
        save_journal = st.form_submit_button("Save today's reflection")
    if save_journal:
        st.session_state.journal_entries[today_key] = {"went_well": went_well, "learned": learned, "tomorrow": tomorrow}
        st.success("Your reflection is saved for this session.")
    st.caption("Your journal is private in this prototype and stored only in the active app session. Add secure account storage before sharing or deploying it broadly.")

# ---------------- FOCUS MODE ----------------
elif st.session_state.page == "Focus Mode":
    hero("Focus mode.", "Make a little space for one thing at a time.")
    st.write("Choose a comfortable focus window. You can pause or stop whenever you need to.")
    focus_minutes = st.select_slider("Focus session length", options=[5, 10, 15, 20, 25, 30], value=15, format_func=lambda x: f"{x} minutes")
    focus_task = st.text_input("What would you like to focus on?", placeholder="One small task")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader(f"{focus_minutes} minute focus session")
    st.caption("This version is a simple session planner, not a live countdown timer. Start your device's timer if you'd like an audible alert.")
    if st.button("Start focus session", use_container_width=True):
        st.session_state.focus_started = {"minutes": focus_minutes, "task": focus_task.strip(), "started": datetime.now().strftime("%I:%M %p")}
        st.toast("Your focus session is ready. You’ve got this.", icon="🎯")
    if st.session_state.get("focus_started"):
        st.info(f"Current session: {st.session_state.focus_started['minutes']} minutes · {st.session_state.focus_started['task'] or 'Open focus time'} · Started {st.session_state.focus_started['started']}")
        if st.button("Finish focus session"):
            st.session_state.focus_sessions += 1
            st.session_state.xp += 10
            st.session_state.level = 1 + st.session_state.xp // 250
            del st.session_state["focus_started"]
            st.success("Focus session complete · +10 XP")
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- PERSONAL STYLE BOARD ----------------
elif st.session_state.page == "Style Board":
    hero("Personal style board.", "Collect outfit ideas and describe the style you want to explore.")
    with st.form("style_board_form", clear_on_submit=True):
        look_name = st.text_input("Name this look", placeholder="Everyday casual")
        look_details = st.text_area("Describe the outfit or idea", placeholder="Colors, clothing pieces, accessories, or the occasion...")
        save_look = st.form_submit_button("Save look")
    if save_look and look_name.strip():
        st.session_state.style_board.append({"name": look_name.strip(), "details": look_details.strip()})
        st.success("Look added to your board.")
        st.rerun()
    if not st.session_state.style_board:
        st.info("Your board is ready for outfit ideas. Add a look whenever inspiration strikes.")
    for i, look in enumerate(st.session_state.style_board):
        with st.container(border=True):
            st.markdown(f"**{look['name']}**")
            st.write(look["details"] or "No notes added yet.")
            if st.button("Remove look", key=f"remove_look_{i}"):
                st.session_state.style_board.pop(i)
                st.rerun()
    st.caption("This is a personal idea board, not a rating system. Wear what feels comfortable and expresses your style.")

# ---------------- WEEKLY REPORT ----------------
elif st.session_state.page == "Weekly Report":
    hero("Your weekly report.", "A calm recap of the effort and learning you put in this week.")
    from datetime import timedelta
    today = date.today()
    week_days = [(today - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    mission_days = [d for d in week_days if st.session_state.completed.get(d)]
    mission_count = sum(len(st.session_state.completed.get(d, [])) for d in week_days)
    lesson_count = sum(len(v) for v in st.session_state.academy_completed.values())
    c1, c2, c3 = st.columns(3)
    c1.metric("Missions completed", mission_count)
    c2.metric("Active days", len(mission_days))
    c3.metric("Current streak", f"{current_streak()} days")
    st.subheader("Your week")
    for day in week_days:
        count = len(st.session_state.completed.get(day, []))
        st.write(f"**{date.fromisoformat(day).strftime('%a, %b %d')}**  ·  {count} missions")
    st.subheader("Learning and growth")
    st.write(f"Academy lessons completed: **{lesson_count}**")
    st.write(f"Focus sessions completed: **{st.session_state.focus_sessions}**")
    st.caption("This report reflects activity available in the current app session. A database would be needed for a lasting weekly history.")

# ---------------- PROGRESS ----------------
elif st.session_state.page == "Progress":
    hero("Your progress.", "Celebrate what you've done. Progress is not a competition.")
    done, total = progress_counts()
    c1, c2, c3 = st.columns(3)
    c1.metric("Today's missions", f"{done}/{total}")
    c2.metric("All-time tasks completed", st.session_state.all_time_completions)
    c3.metric("Current streak", f"{current_streak()} days")
    st.subheader("Today's progress")
    st.progress(done / total if total else 0.0)
    st.caption(f"{done} of {total} missions completed today. This resets with a new day.")
    st.subheader("All-time progress")
    st.metric("Tasks completed since starting this session", st.session_state.all_time_completions)
    st.caption("All-time progress counts completed missions and is not a percentage because there is no fixed lifetime task total.")
    st.subheader("Your rewards")
    st.write(f"🪙 **{st.session_state.coins} coins**  ·  ⭐ **{st.session_state.xp} XP**  ·  **Level {st.session_state.level}**")
    st.subheader("Achievement badges")
    for badge_name, badge_desc, unlocked in earned_badges():
        st.write(("🏅" if unlocked else "🔒") + f" **{badge_name}** — {badge_desc}" + (" · Unlocked" if unlocked else ""))
    st.caption("This prototype keeps progress in the active Streamlit session. A permanent account system and database would be needed for reliable cross-device history.")

# ---------------- AVATAR ----------------
elif st.session_state.page == "My Avatar":
    hero("Your avatar.", "A friendly cartoon character you can customize to represent you.")
    left, right = st.columns([1, 2])
    with left:
        st.markdown('<div class="panel" style="text-align:center">', unsafe_allow_html=True)
        st.markdown(f"<div style='font-size:76px'>{avatar_preview()}</div>", unsafe_allow_html=True)
        st.markdown(f"**{st.session_state.avatar_name}**")
        st.caption(f"Level {st.session_state.level}")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.text_input("Avatar name", key="avatar_name")
        st.selectbox("Skin tone", ["Light", "Warm", "Medium", "Deep"], key="avatar_skin")
        st.selectbox("Hairstyle", ["Short", "Straight", "Wavy", "Curly", "Long"], key="avatar_hair")
        st.selectbox("Hair color", ["Dark brown", "Black", "Blonde", "Red", "Silver", "Purple"], key="avatar_hair_color")
        st.selectbox("Outfit", ["Starter outfit"] + [x for x in st.session_state.owned_items if x.startswith("Outfit:")], key="avatar_outfit")
        st.selectbox("Accessory", ["None"] + [x for x in st.session_state.owned_items if x.startswith("Accessory:")], key="avatar_accessory")
        st.caption("This is a simple in-app preview. A fully rendered Bitmoji-style 3D avatar would require a dedicated avatar graphics system.")

# ---------------- SHOP ----------------
elif st.session_state.page == "Avatar Shop":
    hero("Avatar shop.", "Use coins you've earned to unlock customization items.")
    st.metric("Your balance", f"🪙 {st.session_state.coins} coins")
    shop = [
        ("Outfit: Purple streetwear", 100, "A purple everyday outfit"),
        ("Outfit: Silver varsity", 150, "A silver-accented varsity look"),
        ("Outfit: Cozy hoodie", 120, "A relaxed hoodie outfit"),
        ("Accessory: Silver chain", 80, "A simple silver accessory"),
        ("Accessory: Purple headphones", 110, "A purple headphone accessory"),
        ("Accessory: Star glasses", 90, "A pair of playful glasses"),
        ("Hair: Textured style", 100, "A new hairstyle option"),
    ]
    cols = st.columns(2)
    for i, (item, price, desc) in enumerate(shop):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{item}**")
                st.caption(desc)
                st.write(f"🪙 {price} coins")
                if item in st.session_state.owned_items:
                    st.success("Unlocked")
                elif st.button(f"Unlock for {price}", key=f"buy_{i}", use_container_width=True):
                    if st.session_state.coins >= price:
                        st.session_state.coins -= price
                        st.session_state.owned_items.append(item)
                        st.success(f"Unlocked {item}!")
                        st.rerun()
                    else:
                        st.warning("You need more coins. Complete a few missions to earn them.")

# ---------------- FRIENDS ----------------
elif st.session_state.page == "Friends & Challenges":
    hero("LEVEL UP Social.", "Encourage each other and work toward shared goals.")
    st.info("Friend profiles, invitations, and live challenges need user accounts and a shared database/server. This page is a local prototype preview; adding someone here does not send a real invitation.")
    if not st.session_state.friend_code:
        st.session_state.friend_code = "LU-" + str(random.randint(100000, 999999))
    st.markdown(f"**Your demo friend code:** `{st.session_state.friend_code}`")
    friend_name = st.text_input("Friend's display name")
    friend_code = st.text_input("Friend code (optional)")
    if st.button("Add demo friend"):
        if friend_name.strip() and friend_name.strip() not in st.session_state.friends:
            st.session_state.friends.append(friend_name.strip())
            st.success(f"{friend_name.strip()} added to your local demo list.")
            st.rerun()
    if st.session_state.friends:
        st.subheader("Your demo friends")
        for friend in st.session_state.friends:
            st.write(f"🧑 {friend}")
    st.subheader("Challenge ideas")
    challenge_options = ["7-day consistency challenge", "Try a new skill this week", "Daily reading or learning challenge", "Get outside for a little movement"]
    chosen_challenge = st.selectbox("Choose a challenge to try", challenge_options)
    if st.button("Add challenge to my list"):
        safe_list_add(st.session_state.challenges, chosen_challenge)
        st.success("Challenge added!")
    for challenge in st.session_state.challenges:
        st.write(f"🏆 {challenge}")
    st.caption("Profiles should be private by default, with block/report controls and clear choices about what gets shared before a real social launch.")

# ---------------- HAIRCARE ----------------
elif st.session_state.page == "Haircare Advisor":
    hero("Your haircare guide.", "Choose your hair type and get practical care ideas.")
    hair = st.selectbox("What's your hair type?", ["Straight", "Wavy", "Curly", "Coily", "Not sure"], key="hair_type_input")
    goal = st.selectbox("What kind of advice would help?", [
        "Easy everyday routine", "Washing and conditioning", "Detangling", "Styling ideas", "Dryness and frizz"
    ], key="hair_goal_input")
    if st.button("Get my haircare advice"):
        st.session_state.hair_type = hair
        st.session_state.hair_goal = goal
        prompt = (
            f"My hair type is {hair}. I want advice about {goal}. "
            "Give age-appropriate, practical, gentle haircare guidance. Avoid assumptions about ethnicity, gender, "
            "or exact hair needs. Mention that hair varies within each type and suggest trying one change at a time. "
            "Keep it friendly and concise, with a simple routine and optional tips."
        )
        st.session_state.hair_advice = ask_ai(
            "You are a helpful, careful haircare educator. Give general cosmetic care suggestions, not medical diagnosis. "
            "Avoid expensive product requirements and never imply any hair type is better.",
            prompt, 500
        ) or "Groq is not connected, so personalized AI advice is unavailable right now. You can still use a gentle routine: cleanse as needed, condition when useful, detangle gently, and avoid excessive heat."
    if st.session_state.hair_advice:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(st.session_state.hair_advice)
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- SKINCARE / HYGIENE ----------------
elif st.session_state.page == "Skincare & Hygiene":
    hero("Self-care basics.", "Comfortable, simple routines — no perfection required.")
    tabs = st.tabs(["Morning", "Evening", "Hygiene"])
    with tabs[0]:
        st.checkbox("Gently cleanse or rinse my face", key="skin_am_clean")
        st.checkbox("Moisturize if my skin feels dry", key="skin_am_moist")
        st.checkbox("Use sunscreen when going outdoors", key="skin_am_spf")
    with tabs[1]:
        st.checkbox("Gently wash away the day", key="skin_pm_clean")
        st.checkbox("Moisturize if needed", key="skin_pm_moist")
        st.checkbox("Keep my routine simple and comfortable", key="skin_pm_simple")
    with tabs[2]:
        for item in ["Brush teeth", "Wash hands regularly", "Put on clean clothes", "Use deodorant if I want or need it", "Shower or freshen up as needed"]:
            st.checkbox(item, key="hyg_" + item)
        st.info("You don't need lots of products. Keep routines comfortable and practical.")

# ---------------- FITNESS ----------------
elif st.session_state.page == "Fitness":
    hero("Move with confidence.", "Build coordination, mobility, and energy at a comfortable pace.")
    st.info("Choose movement you enjoy, take breaks, and stop if something hurts or you feel unwell. This is general information, not a medical or athletic training plan.")
    goal = st.selectbox("Choose a movement focus", [
        "Overall fitness", "Core stability", "Upper-body movement", "Leg strength", "Flexibility and mobility", "Endurance"
    ], key="fitness_goal_select")
    options = {
        "Overall fitness": ["Easy walk or march in place", "Wall push-ups if comfortable", "Chair sit-to-stand", "Gentle stretch"],
        "Core stability": ["Bird dog", "Dead bug", "Glute bridge", "Gentle standing balance"],
        "Upper-body movement": ["Wall push-ups", "Arm circles", "Wall shoulder slides", "Gentle stretch"],
        "Leg strength": ["Chair sit-to-stand", "Calf raises", "Gentle step-ups on a safe low step", "Easy walk"],
        "Flexibility and mobility": ["Shoulder rolls", "Ankle circles", "Gentle seated twist", "Comfortable full-body stretch"],
        "Endurance": ["Easy walk", "Dance to a favorite song", "March in place", "Bike ride with appropriate safety gear"],
    }
    st.caption("Pick a few activities you enjoy. Rest days are part of a balanced routine.")
    for item in options[goal]:
        st.checkbox(item, key=f"move_{goal}_{item}")
    st.checkbox("I made time for rest and recovery", key=f"recovery_{goal}")

# ---------------- SMART SNACKS ----------------
elif st.session_state.page == "Smart Snacks":
    hero("Smart Snacks.", "Explore satisfying snack ideas with different flavors and nutrients.")
    st.write("Type a food you enjoy. LEVEL UP can suggest other options—not because your favorite food is bad, but to give you ideas.")
    with st.form("snack_form", clear_on_submit=True):
        food = st.text_input("What food are you thinking of?", placeholder="For example: chips, cookies, yogurt...")
        submitted = st.form_submit_button("Find other snack ideas")
    if submitted and food.strip():
        answer = ask_ai(
            "You are a supportive, nonjudgmental food-ideas assistant for a teenager. Never label foods as bad, forbidden, guilty, clean, or cheat foods. "
            "Do not discuss weight loss, calorie restriction, dieting, body size, or eating less. Do not suggest skipping meals. "
            "Offer 3-4 accessible snack alternatives with similar flavor, texture, or convenience. Explain briefly what each can offer nutritionally in neutral language. "
            "Respect allergies/preferences and recommend checking with a trusted adult for allergy or medical-diet concerns.",
            f"I enjoy or am considering {food}. Suggest other snack ideas I might also enjoy.", 450
        )
        st.session_state.snack_history.insert(0, {"food": food.strip(), "answer": answer or "AI is not connected right now. Try pairing a familiar snack with something you enjoy, such as fruit, yogurt, cheese, or nuts if those work for you."})
    for entry in st.session_state.snack_history[:5]:
        with st.expander(f"Ideas for: {entry['food']}", expanded=True):
            st.markdown(entry["answer"])
    st.caption("All foods can fit into a varied way of eating. These are ideas, not rules.")

# ---------------- FRAGRANCE FINDER ----------------
elif st.session_state.page == "Fragrance Finder":
    hero("Fragrance Finder.", "Explore scents that fit the occasion and the kind of fragrance you enjoy.")
    with st.form("fragrance_form"):
        age_range = st.selectbox("Age range", ["Under 13", "13–15", "16–17", "18 or older", "Prefer not to say"])
        purpose = st.selectbox("What are you choosing a fragrance for?", ["Everyday", "School or work", "Special occasion", "Going out", "Sports or casual", "Gift"])
        scent = st.multiselect("Which scent styles sound good?", ["Fresh and clean", "Citrus", "Sweet", "Woody", "Warm and cozy", "Floral", "Spicy"])
        strength = st.selectbox("What strength do you prefer?", ["Light and subtle", "Moderate", "Not sure"])
        fragrance_submit = st.form_submit_button("Find fragrance ideas")
    if fragrance_submit:
        prompt = (
            f"Age range: {age_range}. Purpose: {purpose}. Preferred scent styles: {', '.join(scent) if scent else 'open to suggestions'}. "
            f"Preferred strength: {strength}. Suggest 4 age-appropriate fragrance options across brands and genders. "
            "For younger users, prioritize light, subtle, comfortable scents and remind them to follow school rules, use products as directed, "
            "and consider fragrance sensitivities. Do not imply expensive or strong fragrances are better. "
            "Give name, scent profile, why it may fit the occasion, and an approximate price tier only if known. "
            "Do not invent exact prices or claim a product is suitable based on age alone."
        )
        result = ask_ai("You are a balanced fragrance guide. Keep recommendations age-appropriate, inclusive of all genders, and nonjudgmental.", prompt, 650)
        st.session_state.fragrance_result = result or "Groq is not connected. Once connected, this section can suggest fragrance ideas based on your choices."
    if "fragrance_result" in st.session_state:
        st.markdown(st.session_state.fragrance_result)
        save_name = st.text_input("Save a fragrance to your collection", key="save_fragrance_name")
        if st.button("Save fragrance") and save_name.strip():
            safe_list_add(st.session_state.fragrance_saved, save_name.strip())
            st.success("Saved to your fragrance collection.")
    if st.session_state.fragrance_saved:
        st.subheader("My fragrance collection")
        for item in st.session_state.fragrance_saved:
            st.write(f"• {item}")

# ---------------- TEXTING AI ----------------
elif st.session_state.page == "Texting AI":
    hero("Texting practice.", "Practice friendly, confident messages without pressure.")
    scenario = st.selectbox("Choose a practice situation", [
        "Starting a friendly conversation", "Keeping a conversation going",
        "Replying when someone gives a short answer", "Asking someone to hang out respectfully",
        "Handling an awkward moment"
    ], key="text_scenario")
    st.caption("This is a fictional practice partner. Keep messages respectful, accept boundaries, and remember nobody owes an immediate reply.")
    show_chat(st.session_state.texting_history, "Send a message to begin.")
    with st.form("texting_form", clear_on_submit=True):
        message = st.text_input("Your message", placeholder="Type what you'd send...")
        send = st.form_submit_button("Send message")
    if send and message.strip():
        st.session_state.texting_history.append({"role": "user", "content": message.strip()})
        reply = ask_chat(
            st.session_state.texting_history,
            f"You are a fictional, age-appropriate conversation practice partner for a teenager. Scenario: {scenario}. "
            "Reply naturally and briefly. Be kind and realistic. No sexual content, manipulation, pressure, or adult themes. "
            "Model respect, boundaries, and accepting no. Offer one short helpful tip when useful."
        )
        st.session_state.texting_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Clear texting practice"):
        st.session_state.texting_history = []
        st.rerun()

# ---------------- CONVERSATION PRACTICE ----------------
elif st.session_state.page == "Conversation Practice":
    hero("Real-life conversation practice.", "Try a situation and build confidence through practice.")
    scenario = st.selectbox("Choose a situation", [
        "Meeting someone new", "Talking to a classmate", "Joining a group conversation",
        "Giving someone a friendly compliment", "Making plans with a friend"
    ], key="conversation_scenario_select")
    st.caption("The AI plays a fictional person. This is practice, not a test. Pause or restart whenever you want.")
    show_chat(st.session_state.conversation_history, "Start with what you might say out loud.")
    with st.form("conversation_form", clear_on_submit=True):
        message = st.text_input("What would you say?", placeholder="Type your opening line...")
        send = st.form_submit_button("Say it")
    if send and message.strip():
        st.session_state.conversation_history.append({"role": "user", "content": message.strip()})
        reply = ask_chat(
            st.session_state.conversation_history,
            f"You are a fictional, age-appropriate person in a conversation practice scenario for a teenager. Scenario: {scenario}. "
            "Respond naturally in one or two sentences. Keep it friendly and respectful. No sexual content, adult themes, manipulation, or pressure. "
            "Respect boundaries and stay in character unless the user asks for feedback."
        )
        st.session_state.conversation_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Restart conversation practice"):
        st.session_state.conversation_history = []
        st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption(f"LEVEL UP • {MOTTO} • Be kind to yourself")
