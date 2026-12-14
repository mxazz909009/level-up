import streamlit as st
from datetime import date
from groq import Groq

# =========================================================
# LEVEL UP — dark luxury, checklist-first personal growth app
# =========================================================
st.set_page_config(
    page_title="LEVEL UP",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
.tile { background:linear-gradient(145deg,#211a30,#17151f); border:1px solid #383047; border-radius:17px; padding:17px; min-height:120px; }
.tile-icon { font-size:23px; margin-bottom:8px; }
.tile-title { color:#fff; font-weight:700; font-size:16px; }
.tile-sub { color:#aaa5b8; font-size:12px; margin-top:4px; }
.panel { background:rgba(23,21,31,.92); border:1px solid #302a3d; border-radius:18px; padding:18px 20px; margin:8px 0 16px; }
.muted { color:#aaa5b8; font-size:13px; }
div.stButton > button { border-radius:12px; border:1px solid #7655ca; background:linear-gradient(120deg,#7655ca,#4e348e); color:white; font-weight:700; }
div.stButton > button:hover { border-color:#b49aff; color:white; }
[data-testid="stMetric"] { background:#17151f; border:1px solid #302a3d; padding:14px; border-radius:14px; }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
CHECKLISTS = {
    "Daily Hygiene": [
        "Brush teeth in the morning",
        "Brush teeth before bed",
        "Wash hands regularly",
        "Use deodorant if I want or need it",
        "Put on clean clothes",
        "Shower or freshen up as needed",
    ],
    "Morning Skincare": [
        "Gently cleanse or rinse my face",
        "Moisturize if my skin feels dry",
        "Apply sunscreen when going outdoors",
    ],
    "Evening Skincare": [
        "Gently wash away the day",
        "Moisturize if needed",
        "Keep my routine simple and comfortable",
    ],
    "Haircare": [
        "Detangle gently if needed",
        "Use products that suit my hair",
        "Protect hair from excessive heat",
        "Clean brushes or combs when needed",
    ],
    "Daily Habits": [
        "Drink water throughout the day",
        "Get some fresh air or movement",
        "Take a screen break",
        "Make time for something I enjoy",
        "Prepare one thing for tomorrow",
    ],
    "Weekly Reset": [
        "Change towels or pillowcase",
        "Clean hair tools or brushes",
        "Tidy one small area",
        "Check supplies for the week",
    ],
}

DEFAULTS = {
    "page": "Home",
    "profile_name": "",
    "hair_type": "Wavy",
    "hair_goal": "Easy everyday routine",
    "checked": {},
    "check_date": str(date.today()),
    "texting_history": [],
    "conversation_history": [],
    "texting_scenario": "Starting a friendly conversation",
    "conversation_scenario": "Meeting someone new",
    "snack_history": [],
    "fitness_goal": "Overall fitness",
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.check_date != str(date.today()):
    st.session_state.checked = {}
    st.session_state.check_date = str(date.today())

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

def ask_ai(instructions, user_prompt, max_tokens=450):
    client = get_client()
    if client is None:
        return ('AI is not connected yet. In Streamlit, open Manage app → Settings → Secrets '
                'and add GROQ_API_KEY = "your-key". Keep the key private.')
    try:
        result = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": user_prompt},
            ],
            max_completion_tokens=max_tokens,
        )
        return (result.choices[0].message.content or "I couldn't create a response just now.").strip()
    except Exception as exc:
        return f"Sorry, the AI couldn't respond. Check the Groq key and try again. ({type(exc).__name__})"

def ask_chat(history, instructions, max_tokens=300):
    client = get_client()
    if client is None:
        return ('AI is not connected yet. Check Streamlit → Manage app → Settings → Secrets '
                'for GROQ_API_KEY. Keep your key private.')
    try:
        result = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "system", "content": instructions}] + history[-12:],
            max_completion_tokens=max_tokens,
        )
        return (result.choices[0].message.content or "I couldn't make a reply just now.").strip()
    except Exception as exc:
        return f"Sorry, the AI couldn't respond. Please try again. ({type(exc).__name__})"

# ---------------- UI HELPERS ----------------
def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="kicker">YOUR PERSONAL GROWTH SPACE</div>'
        f'<div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )

def tile(icon, title, subtitle):
    st.markdown(
        f'<div class="tile"><div class="tile-icon">{icon}</div>'
        f'<div class="tile-title">{title}</div><div class="tile-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )

def checklist_section(name, items, reset_daily=False):
    st.subheader(name)
    completed = 0
    for i, item in enumerate(items):
        key = f"check_{name}_{i}"
        value = st.checkbox(item, key=key)
        completed += int(value)
    st.progress(completed / len(items) if items else 0.0)
    st.caption(f"{completed} of {len(items)} completed")

def show_chat(history, empty_text):
    if not history:
        st.caption(empty_text)
    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# ---------------- SIDEBAR ----------------
NAV = [
    "Home", "Daily Checklists", "Haircare Advisor", "Skincare & Hygiene",
    "Fitness", "Smart Snacks", "Progress", "Texting AI", "Conversation Practice",
]
with st.sidebar:
    st.markdown("## 💜 LEVEL UP")
    st.caption("Small steps. Real progress.")
    chosen = st.radio("YOUR SPACE", NAV, index=NAV.index(st.session_state.page) if st.session_state.page in NAV else 0)
    st.session_state.page = chosen
    st.divider()
    st.caption("Build confidence at your own pace.")

# ---------------- HOME ----------------
if st.session_state.page == "Home":
    hero("Welcome back.", "Small steps. Real progress.")
    total_tasks = sum(len(v) for v in CHECKLISTS.values())
    completed_tasks = 0
    for group, items in CHECKLISTS.items():
        for i in range(len(items)):
            completed_tasks += int(st.session_state.get(f"check_{group}_{i}", False))
    pct = completed_tasks / total_tasks if total_tasks else 0
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("**Today's progress**")
    st.progress(pct)
    st.caption(f"{completed_tasks} of {total_tasks} checklist tasks completed")
    st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Your workspace")
    cards = [
        ("📋", "Daily Routine", "Your checklists", "Daily Checklists"),
        ("✨", "Glow Up", "Hair, skin & hygiene", "Haircare Advisor"),
        ("🏃", "Fitness", "Movement & recovery", "Fitness"),
        ("💬", "AI Practice", "Texting & conversations", "Texting AI"),
    ]
    cols = st.columns(2)
    for idx, (ic, title, sub, page) in enumerate(cards):
        with cols[idx % 2]:
            tile(ic, title, sub)
            if st.button(f"Open {title}", key=f"home_{page}", use_container_width=True):
                st.session_state.page = page
                st.rerun()
    st.caption("You don't need to do everything today. Choose one useful next step.")

# ---------------- DAILY CHECKLISTS ----------------
elif st.session_state.page == "Daily Checklists":
    hero("Your checklists.", "Simple routines you can check off as you go.")
    tabs = st.tabs(["Daily", "Haircare", "Weekly"])
    with tabs[0]:
        checklist_section("Daily Hygiene", CHECKLISTS["Daily Hygiene"])
        checklist_section("Morning Skincare", CHECKLISTS["Morning Skincare"])
        checklist_section("Evening Skincare", CHECKLISTS["Evening Skincare"])
        checklist_section("Daily Habits", CHECKLISTS["Daily Habits"])
    with tabs[1]:
        checklist_section("Haircare", CHECKLISTS["Haircare"])
    with tabs[2]:
        checklist_section("Weekly Reset", CHECKLISTS["Weekly Reset"])

# ---------------- HAIRCARE ADVISOR ----------------
elif st.session_state.page == "Haircare Advisor":
    hero("Your haircare guide.", "Choose your hair type and get practical care ideas.")
    hair = st.selectbox("What's your hair type?", ["Straight", "Wavy", "Curly", "Coily", "Not sure"], key="hair_type_select")
    goal = st.selectbox("What kind of advice would help?", [
        "Easy everyday routine", "Washing and conditioning", "Detangling", "Styling ideas", "Dryness and frizz"
    ], key="hair_goal_select")
    if st.button("Get my haircare advice"):
        st.session_state.hair_type = hair
        st.session_state.hair_goal = goal
        prompt = (
            f"My hair type is {hair}. I want advice about: {goal}. "
            "Give age-appropriate, practical, gentle haircare guidance. Avoid assumptions about ethnicity, gender, "
            "or exact hair needs. Mention that hair varies within each type and suggest trying one change at a time. "
            "Keep it friendly and concise, with a simple routine and a few optional tips."
        )
        st.session_state.hair_advice = ask_ai(
            "You are a helpful, careful haircare educator. Give general cosmetic care suggestions, not medical diagnosis. "
            "Avoid expensive product requirements and avoid implying any hair type is better.",
            prompt, 500
        )
    if "hair_advice" in st.session_state:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(st.session_state.hair_advice)
        st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Haircare checklist")
    checklist_section("Haircare", CHECKLISTS["Haircare"])

# ---------------- SKINCARE & HYGIENE ----------------
elif st.session_state.page == "Skincare & Hygiene":
    hero("Self-care checklists.", "Comfortable, simple routines — no perfection required.")
    tabs = st.tabs(["Morning", "Evening", "Hygiene"])
    with tabs[0]:
        checklist_section("Morning Skincare", CHECKLISTS["Morning Skincare"])
    with tabs[1]:
        checklist_section("Evening Skincare", CHECKLISTS["Evening Skincare"])
    with tabs[2]:
        checklist_section("Daily Hygiene", CHECKLISTS["Daily Hygiene"])
        st.info("Keep routines comfortable and practical. You don't need lots of products; gentle basics are often enough.")

# ---------------- FITNESS ----------------
elif st.session_state.page == "Fitness":
    hero("Move with confidence.", "Build strength, coordination, mobility, and energy at a comfortable pace.")
    st.info("These are general beginner ideas, not a medical or athletic training plan. Take breaks, choose comfortable movements, and stop if something hurts or you feel unwell. Ask a trusted adult or healthcare professional about injuries or health concerns.")
    goal = st.selectbox("Choose a movement focus", [
        "Overall fitness", "Core strength", "Upper-body strength", "Leg strength", "Flexibility and mobility", "Endurance"
    ])
    options = {
        "Overall fitness": ["Easy walk or march in place", "Wall push-ups if comfortable", "Chair sit-to-stand", "Gentle stretch"],
        "Core strength": ["Bird dog", "Dead bug", "Glute bridge", "Gentle standing balance"],
        "Upper-body strength": ["Wall push-ups", "Arm circles", "Wall shoulder slides", "Gentle stretch"],
        "Leg strength": ["Chair sit-to-stand", "Calf raises", "Gentle step-ups on a safe low step", "Easy walk"],
        "Flexibility and mobility": ["Shoulder rolls", "Ankle circles", "Gentle seated twist", "Comfortable full-body stretch"],
        "Endurance": ["Easy walk", "Dance to a favorite song", "March in place", "Bike ride with appropriate safety gear"],
    }
    st.subheader(f"{goal} checklist")
    st.caption("Choose a few activities you enjoy. You don't need to do every item or exercise hard every day.")
    for item in options[goal]:
        st.checkbox(item, key=f"fitness_{goal}_{item}")
    st.checkbox("I made time for rest and recovery", key=f"fitness_recovery_{goal}")
    st.caption("Focus on how movement feels and what skills you're building, not appearance changes or deadlines.")

# ---------------- SMART SNACKS ----------------
elif st.session_state.page == "Smart Snacks":
    hero("Smart Snacks.", "Explore satisfying snack ideas that offer different nutrients and flavors.")
    st.write("Type a snack or food you enjoy. LEVEL UP will suggest a few other options — not because your favorite food is bad, but to give you more ideas.")
    with st.form("snack_form"):
        food = st.text_input("What food are you thinking of?", placeholder="For example: potato chips, cookies, ice cream...")
        submitted = st.form_submit_button("Find other snack ideas")
    if submitted and food.strip():
        with st.spinner("Finding some ideas..."):
            answer = ask_ai(
                "You are a supportive, nonjudgmental food-ideas assistant for a teenager. Never label foods as bad, forbidden, guilty, clean, or cheat foods. "
                "Do not discuss weight loss, calorie restriction, dieting, body size, or eating less. Do not suggest skipping meals. "
                "Offer 3-4 accessible snack alternatives with a similar flavor, texture, or convenience where possible. "
                "Explain briefly what each option can offer nutritionally in neutral language. Include flexible add-ons and respect allergies/preferences. "
                "If the input suggests an allergy or medical diet, advise checking with a trusted adult or qualified professional.",
                f"I enjoy or am considering: {food}. Suggest other snack ideas that I might also enjoy."
            )
        st.session_state.snack_history.insert(0, {"food": food.strip(), "answer": answer})
    if st.session_state.snack_history:
        for entry in st.session_state.snack_history[:5]:
            with st.expander(f"Ideas for: {entry['food']}", expanded=True):
                st.markdown(entry["answer"])
    st.caption("All foods can fit into a varied way of eating. These are ideas, not rules.")

# ---------------- PROGRESS ----------------
elif st.session_state.page == "Progress":
    hero("Your progress.", "Celebrate the effort, not just the checkmarks.")
    groups = ["Daily Hygiene", "Morning Skincare", "Evening Skincare", "Haircare", "Daily Habits", "Weekly Reset"]
    count = 0
    total = 0
    for group in groups:
        for i in range(len(CHECKLISTS[group])):
            total += 1
            count += int(st.session_state.get(f"check_{group}_{i}", False))
    st.metric("Checklist items completed in this session", f"{count}/{total}")
    st.progress(count / total if total else 0.0)
    st.write("Your progress is personal. Missing a task or a day doesn't erase what you've done.")
    st.caption("This version keeps checklist progress in the current browser session; it does not yet have accounts or permanent saved profiles.")

# ---------------- TEXTING AI ----------------
elif st.session_state.page == "Texting AI":
    hero("Texting practice.", "Practice friendly, confident messages without pressure.")
    st.session_state.texting_scenario = st.selectbox("Choose a practice situation", [
        "Starting a friendly conversation", "Keeping a conversation going",
        "Replying when someone gives a short answer", "Asking someone to hang out respectfully",
        "Handling an awkward moment"
    ], key="text_scenario")
    st.caption("This is a fictional practice partner. Keep messages respectful, accept boundaries, and remember nobody owes an immediate reply.")
    show_chat(st.session_state.texting_history, "Send a message to begin. The AI will play a fictional conversation partner.")
    with st.form("texting_form", clear_on_submit=True):
        message = st.text_input("Your message", placeholder="Type what you'd send...")
        send = st.form_submit_button("Send message")
    if send and message.strip():
        st.session_state.texting_history.append({"role": "user", "content": message.strip()})
        instructions = (
            "You are a fictional, age-appropriate conversation practice partner for a teenager. "
            f"Scenario: {st.session_state.texting_scenario}. Reply naturally and briefly like a real text conversation. "
            "Be kind and realistic. No sexual content, manipulation, pressure, or adult themes. "
            "Model respect, consent, boundaries, and accepting no. Occasionally give one short helpful tip in parentheses when useful."
        )
        reply = ask_chat(st.session_state.texting_history, instructions)
        st.session_state.texting_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Clear texting practice"):
        st.session_state.texting_history = []
        st.rerun()

# ---------------- CONVERSATION PRACTICE ----------------
elif st.session_state.page == "Conversation Practice":
    hero("Real-life conversation practice.", "Try a situation and build confidence through practice.")
    st.session_state.conversation_scenario = st.selectbox("Choose a situation", [
        "Meeting someone new", "Talking to a classmate", "Joining a group conversation",
        "Giving someone a friendly compliment", "Making plans with a friend"
    ], key="conversation_scenario_select")
    st.caption("The AI plays a fictional person. This is practice, not a test. You can pause or restart whenever you want.")
    show_chat(st.session_state.conversation_history, "Start with what you might say out loud.")
    with st.form("conversation_form", clear_on_submit=True):
        message = st.text_input("What would you say?", placeholder="Type your opening line...")
        send = st.form_submit_button("Say it")
    if send and message.strip():
        st.session_state.conversation_history.append({"role": "user", "content": message.strip()})
        instructions = (
            "You are a fictional, age-appropriate person in a realistic conversation practice scenario for a teenager. "
            f"Scenario: {st.session_state.conversation_scenario}. Respond naturally in one or two sentences. "
            "Keep it friendly and respectful. No sexual content, adult themes, manipulation, or pressure. Respect boundaries. "
            "Stay in character unless the user asks for feedback."
        )
        reply = ask_chat(st.session_state.conversation_history, instructions)
        st.session_state.conversation_history.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Restart conversation practice"):
        st.session_state.conversation_history = []
        st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption("LEVEL UP • Build confidence at your own pace • Be kind to yourself")
