import streamlit as st
from datetime import date
from groq import Groq

# ---------------- PAGE SETUP ----------------
st.set_page_config(
    page_title="LEVEL UP",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- STYLE ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --purple:#9b7cff; --purple2:#6f4bd8; --panel:#17151f; --muted:#aaa5b8; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(circle at 85% 0%, #24183e 0%, #111016 35%, #0b0a0f 75%); color:#f6f3ff; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.03em; }
.hero { padding:28px 30px; border:1px solid #3a2b5c; border-radius:22px; background:linear-gradient(120deg,rgba(112,75,216,.24),rgba(255,255,255,.035)); margin-bottom:20px; }
.hero-kicker { color:#c2afff; font-size:12px; font-weight:700; letter-spacing:.18em; text-transform:uppercase; }
.hero-title { font-size:42px; font-weight:700; margin:4px 0 2px; }
.hero-sub { color:#c3bdcf; font-size:15px; }
.panel { background:rgba(23,21,31,.9); border:1px solid #302a3d; border-radius:18px; padding:18px 20px; margin:8px 0 16px; }
.metric { background:#17151f; border:1px solid #302a3d; padding:16px; border-radius:16px; }
.small-muted { color:#aaa5b8; font-size:13px; }
div.stButton > button { border-radius:12px; border:1px solid #7655ca; background:linear-gradient(120deg,#7655ca,#4e348e); color:white; font-weight:700; }
div.stButton > button:hover { border-color:#b49aff; color:white; }
[data-testid="stSidebar"] { background:#100e16; border-right:1px solid #292333; }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------
def init_state():
    defaults = {
        "page": "Dashboard",
        "profile_name": "",
        "quiz_done": False,
        "quiz_goal": "Build confidence",
        "quiz_focus": "Consistency",
        "quiz_time": "15 minutes",
        "habits": ["Drink water", "Get some fresh air", "Tidy one small area"],
        "completed_habits": [],
        "daily_date": str(date.today()),
        "fitness_goal": "Overall fitness",
        "fitness_days": "3 days per week",
        "fitness_checks": [],
        "texting_history": [],
        "conversation_history": [],
        "texting_scenario": "Starting a friendly conversation",
        "conversation_scenario": "Meeting someone new",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

if st.session_state.daily_date != str(date.today()):
    st.session_state.completed_habits = []
    st.session_state.daily_date = str(date.today())
    st.session_state.fitness_checks = []

# ---------------- GROQ AI ----------------
def get_groq_client():
    try:
        api_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        api_key = ""
    if not api_key:
        return None
    try:
        return Groq(api_key=api_key)
    except Exception:
        return None

def ai_reply(history, instructions, max_tokens=350):
    client = get_groq_client()
    if client is None:
        return ("AI isn't connected yet. Add your Groq key in Streamlit → Manage app → "
                "Settings → Secrets using: GROQ_API_KEY = \"your-key\"")
    try:
        messages = [{"role": "system", "content": instructions}] + history[-12:]
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            max_completion_tokens=max_tokens,
        )
        answer = response.choices[0].message.content
        return (answer or "I couldn't make a reply just now. Try again.").strip()
    except Exception as exc:
        return f"Sorry, the AI couldn't respond. Please check your Groq key and try again. ({type(exc).__name__})"

# ---------------- HELPERS ----------------
def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">YOUR PERSONAL GROWTH SPACE</div>'
        f'<div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )

def go(page):
    st.session_state.page = page

def render_chat(history, empty_message):
    if not history:
        st.caption(empty_message)
    for item in history:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 💜 LEVEL UP")
    st.caption("Build confidence at your own pace.")
    pages = [
        "Dashboard", "Intro Quiz", "My Daily Plan", "Progress",
        "Glow Up Guide", "Fitness & Training", "Texting AI", "Real-Life Practice"
    ]
    selected = st.radio("YOUR SPACE", pages, index=pages.index(st.session_state.page))
    st.session_state.page = selected
    st.divider()
    st.caption("Small steps. Real progress.")

# ---------------- DASHBOARD ----------------
if st.session_state.page == "Dashboard":
    hero("Become your own standard.", "A calm place to build useful habits, confidence, and skills — one day at a time.")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="metric"><div class="small-muted">TODAY</div><h2>One step</h2><div class="small-muted">Progress over perfection</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric"><div class="small-muted">HABITS DONE</div><h2>{len(st.session_state.completed_habits)}/{len(st.session_state.habits)}</h2><div class="small-muted">Your daily checklist</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="metric"><div class="small-muted">YOUR FOCUS</div><h2>Consistency</h2><div class="small-muted">Keep showing up</div></div>', unsafe_allow_html=True)
    st.subheader("Your next steps")
    a, b = st.columns(2)
    with a:
        st.markdown('<div class="panel"><h3>🗓️ Daily plan</h3><p class="small-muted">Choose a few realistic habits and check them off as you go.</p></div>', unsafe_allow_html=True)
        if st.button("Open my daily plan", use_container_width=True):
            go("My Daily Plan"); st.rerun()
    with b:
        st.markdown('<div class="panel"><h3>💬 Practice conversations</h3><p class="small-muted">Try friendly, respectful conversation practice with AI.</p></div>', unsafe_allow_html=True)
        if st.button("Open conversation practice", use_container_width=True):
            go("Real-Life Practice"); st.rerun()
    st.info("LEVEL UP is a personal practice tool. You don't need to change how you look or be perfect to make progress.")

# ---------------- INTRO QUIZ ----------------
elif st.session_state.page == "Intro Quiz":
    hero("Let's set your direction.", "A few quick choices help shape your personal plan.")
    with st.form("intro_quiz"):
        name = st.text_input("What should we call you? (Optional)", value=st.session_state.profile_name)
        goal = st.selectbox("What's one thing you'd like to work on?", [
            "Build confidence", "Create better routines", "Improve communication",
            "Learn new skills", "Feel more organized"
        ])
        focus = st.selectbox("What helps you most?", ["Consistency", "Small challenges", "Clear routines", "Encouragement"])
        time_choice = st.selectbox("How much time feels realistic on a typical day?", ["5 minutes", "10 minutes", "15 minutes", "20 minutes"])
        submitted = st.form_submit_button("Create my focus")
    if submitted:
        st.session_state.profile_name = name.strip()
        st.session_state.quiz_goal = goal
        st.session_state.quiz_focus = focus
        st.session_state.quiz_time = time_choice
        st.session_state.quiz_done = True
        st.success("Your focus has been saved for this session.")
    if st.session_state.quiz_done:
        st.markdown("### Your current focus")
        st.write(f"**Goal:** {st.session_state.quiz_goal}")
        st.write(f"**Approach:** {st.session_state.quiz_focus}")
        st.write(f"**Daily time:** {st.session_state.quiz_time}")

# ---------------- DAILY PLAN ----------------
elif st.session_state.page == "My Daily Plan":
    hero("Your daily plan.", "Keep it simple. A few small actions are enough.")
    st.write("Check off each habit when you've done it. Your checklist resets on a new day.")
    for habit in st.session_state.habits:
        checked = habit in st.session_state.completed_habits
        new_value = st.checkbox(habit, value=checked, key=f"habit_{habit}")
        if new_value and habit not in st.session_state.completed_habits:
            st.session_state.completed_habits.append(habit)
        elif not new_value and habit in st.session_state.completed_habits:
            st.session_state.completed_habits.remove(habit)
    total = len(st.session_state.habits)
    done = len(st.session_state.completed_habits)
    st.progress(done / total if total else 0.0)
    st.caption(f"{done} of {total} habits completed today.")
    with st.form("add_habit"):
        new_habit = st.text_input("Add a habit (keep it realistic)")
        add = st.form_submit_button("Add habit")
    if add and new_habit.strip():
        if new_habit.strip() not in st.session_state.habits:
            st.session_state.habits.append(new_habit.strip())
            st.rerun()
        else:
            st.warning("That habit is already on your list.")

# ---------------- PROGRESS ----------------
elif st.session_state.page == "Progress":
    hero("Your progress.", "Notice the effort you're putting in, not just the boxes you tick.")
    done = len(st.session_state.completed_habits)
    total = len(st.session_state.habits)
    st.metric("Today's habits completed", f"{done}/{total}")
    st.progress(done / total if total else 0.0)
    st.subheader("Your current goals")
    st.write(f"**Main focus:** {st.session_state.quiz_goal}")
    st.write(f"**Daily time target:** {st.session_state.quiz_time}")
    st.caption("Progress is personal. A missed day doesn't erase the effort you've already made.")

# ---------------- GLOW UP GUIDE ----------------
elif st.session_state.page == "Glow Up Guide":
    hero("Glow Up Guide.", "Simple self-care ideas focused on comfort, health, and personal style.")
    tab1, tab2, tab3, tab4 = st.tabs(["Skincare", "Haircare", "Hygiene", "Style"])
    with tab1:
        st.subheader("A gentle routine")
        st.markdown("- Use a gentle cleanser if you need one.\n- Moisturize when your skin feels dry.\n- Use broad-spectrum sunscreen during daytime outdoor activities.\n- Introduce new products one at a time and stop if irritation occurs.")
    with tab2:
        st.subheader("Haircare basics")
        st.markdown("- Choose a routine that suits your hair type and schedule.\n- Avoid harsh brushing or excessive heat.\n- Keep tools clean and ask a trusted stylist for help with a new cut.")
    with tab3:
        st.subheader("Everyday hygiene")
        st.markdown("- Brush teeth twice a day and floss regularly.\n- Wear clean clothes and change after sweaty activities.\n- Wash hands regularly and shower as needed.")
    with tab4:
        st.subheader("Personal style")
        st.markdown("- Wear clothes that feel comfortable and fit your activities.\n- Try colors or combinations you enjoy.\n- Your style is yours — there's no single right look.")

# ---------------- FITNESS ----------------
elif st.session_state.page == "Fitness & Training":
    hero("Move with confidence.", "Build strength, coordination, mobility, and energy at a comfortable pace.")
    st.info("These are general beginner ideas, not a medical or athletic training plan. Move in a pain-free range, take breaks, drink water, and stop if you feel unwell. If you have an injury or health concern, ask a trusted adult or healthcare professional before starting.")
    goal = st.selectbox("Choose a fitness goal", [
        "Core strength", "Overall fitness", "Upper-body strength", "Leg strength",
        "Flexibility and mobility", "Endurance"
    ], key="fitness_goal_select")
    challenge = st.selectbox("Choose a challenge length", ["7 days", "14 days", "30 days"])
    workout_library = {
        "Core strength": [("Dead bug", "6–8 slow reps per side"), ("Bird dog", "6–8 slow reps per side"), ("Glute bridge", "8–12 easy reps")],
        "Overall fitness": [("March in place", "1 minute at an easy pace"), ("Chair sit-to-stand", "8–10 comfortable reps"), ("Wall push-up", "8–10 comfortable reps"), ("Step touch", "1 minute at an easy pace")],
        "Upper-body strength": [("Wall push-up", "8–10 comfortable reps"), ("Arm circles", "20 seconds each direction"), ("Wall shoulder slides", "6–8 slow reps")],
        "Leg strength": [("Chair sit-to-stand", "8–10 comfortable reps"), ("Calf raises", "8–12 easy reps"), ("Standing side leg lift", "6–8 per side")],
        "Flexibility and mobility": [("Shoulder rolls", "20 seconds"), ("Gentle seated twist", "A few comfortable breaths per side"), ("Ankle circles", "10 each direction")],
        "Endurance": [("Easy walk", "5–10 minutes"), ("March in place", "1 minute"), ("Step touch", "1 minute at a steady pace")],
    }
    st.subheader(f"{challenge} • {goal}")
    st.write("A challenge means practicing regularly, not exercising hard every day. Take recovery days and adjust or skip anything uncomfortable.")
    for move, amount in workout_library[goal]:
        st.markdown(f"- **{move}:** {amount}")
    st.markdown("**A balanced week:** Try a few short sessions, include rest days, and choose activities you enjoy.")
    st.caption("There are no promised appearance changes or deadlines. Focus on how movement feels and what skills you are building.")

# ---------------- TEXTING AI ----------------
elif st.session_state.page == "Texting AI":
    hero("Texting practice.", "Practice friendly, confident messages without pressure.")
    scenarios = [
        "Starting a friendly conversation",
        "Keeping a conversation going",
        "Replying when someone gives a short answer",
        "Asking someone to hang out respectfully",
        "Handling a conversation that feels awkward",
    ]
    st.session_state.texting_scenario = st.selectbox("Choose a practice situation", scenarios, key="text_scenario_select")
    st.caption("This is a fictional practice partner. Keep messages respectful, accept boundaries, and remember that nobody owes an immediate reply.")
    render_chat(st.session_state.texting_history, "Send a message to begin. The AI will play a fictional, age-appropriate conversation partner.")
    with st.form("texting_form", clear_on_submit=True):
        message = st.text_input("Your message", placeholder="Type what you'd send...")
        send = st.form_submit_button("Send message")
    if send and message.strip():
        st.session_state.texting_history.append({"role": "user", "content": message.strip()})
        prompt = (
            "You are a fictional, age-appropriate conversation practice partner for a teenager. "
            "Scenario: " + st.session_state.texting_scenario + ". "
            "Reply naturally and briefly like a real text conversation. Be kind and realistic. "
            "Do not use sexual content, manipulation, pressure, or adult themes. "
            "Model respect, consent, boundaries, and accepting no. After your reply, occasionally give one short helpful tip in parentheses only when useful."
        )
        reply = ai_reply(st.session_state.texting_history, prompt)
        st.session_state.texting_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Clear texting practice"):
        st.session_state.texting_history = []
        st.rerun()

# ---------------- REAL-LIFE PRACTICE ----------------
elif st.session_state.page == "Real-Life Practice":
    hero("Real-life conversation practice.", "Try a situation, respond naturally, and build confidence through practice.")
    scenarios = [
        "Meeting someone new",
        "Talking to a classmate",
        "Joining a group conversation",
        "Giving someone a friendly compliment",
        "Making plans with a friend",
    ]
    st.session_state.conversation_scenario = st.selectbox("Choose a situation", scenarios, key="real_scenario_select")
    st.caption("The AI plays a fictional person. This is practice, not a test. You can pause or restart whenever you want.")
    render_chat(st.session_state.conversation_history, "Start with what you might say out loud. The AI will respond as the other person.")
    with st.form("conversation_form", clear_on_submit=True):
        message = st.text_input("What would you say?", placeholder="Type your opening line...")
        send = st.form_submit_button("Say it")
    if send and message.strip():
        st.session_state.conversation_history.append({"role": "user", "content": message.strip()})
        prompt = (
            "You are a fictional, age-appropriate person in a realistic conversation practice scenario for a teenager. "
            "Scenario: " + st.session_state.conversation_scenario + ". "
            "Respond naturally in one or two sentences, like a real person. Keep it friendly and respectful. "
            "No sexual content, adult themes, manipulation, or pressure. Respect boundaries. "
            "Do not break character unless the user asks for feedback."
        )
        reply = ai_reply(st.session_state.conversation_history, prompt)
        st.session_state.conversation_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Restart conversation practice"):
        st.session_state.conversation_history = []
        st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption("LEVEL UP • Build confidence at your own pace • Be kind to yourself")
