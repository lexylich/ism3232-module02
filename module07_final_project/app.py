# app.py
# Author: Lexy Lichtenstein
# Run with: streamlit run app.py

import streamlit as st

import design
from agent import CARD_PATTERN, SupportChatbot
from database import (
    TRY_PREFIX,
    all_advice,
    all_bookings,
    all_exercises,
    all_programs,
    all_tries,
    approve_request,
    create_tables,
    open_sessions,
    reject_request,
    session_ids,
    set_seats,
    status_report,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import StudioTools

COURSE = "Course model (keyword fallback)"
OFFLINE = "Offline mode (keyword rules only)"


def pick_model(choice):
    """Return the model that matches the sidebar choice."""
    if choice == OFFLINE:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def describe(request):
    """Return one line of plain text that says what a request asks for."""
    booking = request["booking_id"]
    value = request["new_value"]
    if value.startswith(TRY_PREFIX):
        return f"Request {request['number']}: weekly try check in from {booking}: {value[len(TRY_PREFIX) :]}"
    return f"Request {request['number']}: move booking {booking} to session {value}"


def show_notice():
    """Show the result of the last click once, then forget it."""
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))


create_tables(DB_FILE)
st.set_page_config(page_title="Next Step Studio")
st.html(design.STYLE)
st.html(design.hero_html())

choice = st.sidebar.radio("Model", [COURSE, OFFLINE])
st.sidebar.caption(
    "Offline mode needs no internet and no AI service. Replies are simpler, "
    "but it can still look things up, file reschedule requests, and hand off "
    "to a person."
)

# Streamlit reruns this whole script on every click, so the chatbot lives in
# session_state. The model is set again on every run from the sidebar choice.
if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Sunny", INSTRUCTIONS, StudioTools(DB_FILE), pick_model(choice)
    )
    st.session_state.screen = []
bot = st.session_state.bot
bot.model = pick_model(choice)

chat_tab, programs_tab, sessions_tab, advice_tab, try_tab, staff_tab = st.tabs(
    ["Chat", "Programs", "Sessions", "Advice", "Try this week", "Staff"]
)

with chat_tab:
    if not st.session_state.screen:
        st.caption(
            "Try: 'I hate my major, any advice?' or 'Can I try one thing this week?' "
            "or 'When does Focus meet?'"
        )
    for role, text in st.session_state.screen:
        with st.chat_message(role):
            # st.text shows the words as typed, so they cannot format the page
            st.text(text)
    prompt = st.chat_input("Ask about programs, sessions, or a small first step")
    if prompt:
        with st.spinner("Thinking..."):
            reply = bot.respond(prompt)
        # A card number is never shown or kept, even on this screen
        shown = CARD_PATTERN.sub("[removed]", prompt)
        st.session_state.screen.append(("user", shown))
        st.session_state.screen.append(("assistant", reply))
        st.rerun()

with programs_tab:
    st.subheader("Programs")
    st.caption(
        "Pick the stage that sounds like you. Ask Sunny in the Chat tab if you are unsure."
    )
    for program in all_programs(DB_FILE):
        with st.container(border=True):
            st.text(f"{program['name']}  ({program['stage']})")
            st.text(program["description"])
            st.text(f"{program['weeks']} weeks, ${program['price']:.2f}")

with sessions_tab:
    st.subheader("Upcoming sessions")
    st.caption("Tell Sunny which one you want and a staff member will confirm it.")
    st.dataframe(open_sessions(DB_FILE), hide_index=True)

with advice_tab:
    st.subheader("Advice library")
    advice = all_advice(DB_FILE)
    topics = sorted({row["topic"] for row in advice})
    st.caption(f"{len(advice)} pieces of advice across {len(topics)} topics.")
    topic = st.selectbox("What is on your mind?", topics)
    for row in advice:
        if row["topic"] == topic:
            with st.container(border=True):
                st.text(row["title"])
                st.text(row["tip"])
                st.text("Try this today: " + row["try_this"])
                st.text("Ask Sunny: " + row["ask_sunny"])

with try_tab:
    st.subheader("Small things to try")
    st.caption(
        "Each one takes a few minutes. Tell Sunny how it went and staff will log it."
    )
    stages = ["Exploring", "Narrowing", "Planning", "Launching"]
    stage = st.radio("Stage", stages, horizontal=True)
    for row in all_exercises(DB_FILE):
        if row["stage"] in (stage, "Any"):
            with st.container(border=True):
                st.text(f"{row['title']}  ({row['minutes']} min)")
                st.text(row["prompt"])
                st.text("How: " + row["steps"])
                st.text("Why it helps: " + row["why"])
                st.text("Look for: " + row["notice"])

with staff_tab:
    show_notice()
    st.subheader("Waiting requests")
    waiting = waiting_requests(DB_FILE)
    if not waiting:
        st.write("No requests are waiting.")
    for request in waiting:
        number = request["number"]
        # Customer text goes through st.text so it cannot plant links or headings
        st.text(describe(request))
        left, right = st.columns(2)
        if left.button("Approve", key=f"approve{number}"):
            approve_request(DB_FILE, number)
            st.session_state.notice = f"Request {number} approved."
            st.rerun()
        if right.button("Reject", key=f"reject{number}"):
            reject_request(DB_FILE, number)
            st.session_state.notice = f"Request {number} rejected."
            st.rerun()

    st.subheader("Bookings")
    st.dataframe(all_bookings(DB_FILE))

    st.subheader("Bookings by status")
    st.dataframe(status_report(DB_FILE))

    st.subheader("Weekly try check ins")
    st.dataframe(all_tries(DB_FILE))

    st.subheader("Update open seats")
    with st.form("seats_form"):
        session_id = st.selectbox("Session", session_ids(DB_FILE))
        seats = st.number_input("Seats open", min_value=0, max_value=50, step=1)
        if st.form_submit_button("Save"):
            set_seats(DB_FILE, session_id, int(seats))
            st.session_state.notice = f"{session_id} now has {int(seats)} seats open."
            st.rerun()
