st.info("These are general beginner ideas, not a medical or athletic training plan. Move in a pain-free range, take breaks, drink water, and stop if you feel unwell. If you have an injury or health concern, ask a trusted adult or healthcare professional before starting.")
    goal = st.selectbox(
        "Choose a fitness goal",
        ["Core strength", "Overall fitness", "Upper-body strength", "Leg strength", "Flexibility and mobility", "Endurance"],
    )
    challenge = st.selectbox("Choose a challenge length", ["7 days", "14 days", "30 days"])
    st.subheader(f"{challenge}: {goal}")
    st.write("A challenge means practicing regularly, not exercising hard every day. Aim for a few short activity sessions each week with recovery days.")
    workout_library = {
        "Core strength": [
            ("Dead bug", "6–8 slow reps per side"),
            ("Bird dog", "6–8 slow reps per side"),
            ("Knee plank", "10–20 seconds, only if comfortable"),
            ("Glute bridge", "8–12 easy reps"),
        ],
        "Overall fitness": [
            ("March in place", "1 minute at an easy pace"),
            ("Chair sit-to-stand", "8–10 comfortable reps"),
            ("Wall push-up", "8–10 comfortable reps"),
            ("Step touch", "1 minute at an easy pace"),
        ],
        "Upper-body strength": [
            ("Wall push-up", "8–10 comfortable reps"),
            ("Arm circles", "20 seconds each direction"),
            ("Wall shoulder slides", "6–8 slow reps"),
            ("Bird dog", "6 reps per side"),
        ],
        "Leg strength": [
            ("Chair sit-to-stand", "8–10 comfortable reps"),
            ("Calf raises", "8–12 easy reps"),
            ("Glute bridge", "8–12 easy reps"),
            ("Standing side leg lift", "6–8 per side"),
        ],
        "Flexibility and mobility": [
            ("Shoulder rolls", "20 seconds"),
            ("Cat-cow stretch", "5–8 gentle reps"),
            ("Standing calf stretch", "15–20 seconds per side"),
            ("Easy seated twist", "15 seconds per side"),
        ],
        "Endurance": [
            ("Brisk walk", "5–10 minutes at a comfortable pace"),
            ("March in place", "1 minute"),
            ("Step touch", "1 minute"),
            ("Easy walk cooldown", "2–3 minutes"),
        ],
    }
    st.markdown("**Example session**")
    for name, dose in workout_library[goal]:
        st.markdown(f"- **{name}:** {dose}")
    st.caption("Start gently. One round is enough; take breaks whenever needed. You can choose an easy walk, a fun sport, or rest instead.")
    st.subheader("Your activity tracker")
    done = workout_completed_today()
    checked = st.checkbox("I completed a comfortable movement session today", value=done, key="workout_today_checkbox")
    if checked != done:
        set_workout_done(checked)
    if challenge == "30 days":
        st.write("**30-day rhythm:** repeat a few comfortable sessions each week, include recovery days, and notice how movement feels over time.")
    elif challenge == "14 days":
        st.write("**14-day rhythm:** try a few sessions across the two weeks, with rest or gentle movement between them.")
    else:
        st.write("**7-day rhythm:** choose 2–3 days for a short session and leave other days for rest or gentle movement.")
    st.caption("There is no need to train every day or chase a particular body shape. Rest is part of getting stronger.")


# ---------- Texting AI ----------
elif page == "Texting AI":
    st.title("Texting Practice")
    st.write("Practice friendly, confident, respectful messages with a fictional conversation partner.")
    st.caption("This is a practice simulation—not a real person or a dating service.")
    scenario = st.selectbox(
        "Choose a situation",
        [
            "Starting a friendly conversation",
            "Getting to know someone",
            "Showing interest respectfully",
            "Replying when someone seems busy",
            "Handling a no kindly",
        ],
    )
    if scenario != st.session_state.get("texting_scenario", ""):
        st.session_state.texting_scenario = scenario
        st.session_state.chat_texting = []
    texting_instructions = (
        "You are a fictional, age-appropriate conversation practice partner for a teen using a social-skills learning app. "
        "Respond naturally and briefly to each message, as a friendly peer in the selected situation. "
        "Do not claim to be a real person, do not create romantic intimacy or act as the user's partner, and do not produce sexual content. "
        "Keep flirting practice mild, respectful, non-pressuring, and focused on kind communication. "
        "Model respecting boundaries and accepting disinterest. If asked, give short supportive feedback about clarity, friendliness, and respect. "
        f"Scenario: {scenario}."
    )
    render_chat(st.session_state.chat_texting, "Send a message below to start practicing.")
    with st.form("texting_form", clear_on_submit=True):
        message = st.text_input("Your message", placeholder="Hey, how's your day going?")
        send = st.form_submit_button("Send message")
    if send and message.strip():
        send_chat_message("chat_texting", message.strip(), texting_instructions)
    if st.button("Restart texting practice"):
        st.session_state.chat_texting = []
        st.rerun()


# ---------- Real-Life Practice ----------
elif page == "Real-Life Practice":
    st.title("Real-Life Conversation Practice")
    st.write("Practice what you might say in everyday situations. The AI will play a fictional conversation partner.")
    scenario = st.selectbox(
        "Choose a scenario",
        [
            "Meeting someone new",
            "Joining a group conversation",
            "Talking to a classmate",
            "Making plans with a friend",
            "A first-date conversation practice",
            "Giving a respectful compliment",
        ],
        key="real_life_scenario",
    )
    if scenario != st.session_state.get("conversation_scenario", ""):
        st.session_state.conversation_scenario = scenario
        st.session_state.chat_conversation = []
    conversation_instructions = (
        "You are a fictional, age-appropriate practice partner in a social confidence exercise for a teen. "
        "Act as a friendly person in the selected everyday scenario and respond naturally in one or two sentences. "
        "Do not claim to be a real person, do not roleplay a romantic relationship, and do not produce sexual content. "
        "Keep the interaction friendly, respectful, and non-pressuring. If the user asks for feedback, comment briefly on "
        "whether their response was clear, friendly, and respectful, and suggest one improvement. "
        "For the first-date scenario, keep it focused on ordinary conversation, listening, and boundaries. "
        f"Scenario: {scenario}."
    )
    render_chat(st.session_state.chat_conversation, "Choose a scenario and say your opening line below.")
    with st.form("conversation_form", clear_on_submit=True):
        message = st.text_input("What would you say?", placeholder="Hey, I don't think we've met before.")
        send = st.form_submit_button("Say it")
    if send and message.strip():
        send_chat_message("chat_conversation", message.strip(), conversation_instructions)
    if st.button("Restart conversation practice"):
        st.session_state.chat_conversation = []
        st.rerun()


# ---------- Footer ----------
st.divider()
st.caption("LEVEL UP • Build confidence at your own pace • Be kind to yourself")
