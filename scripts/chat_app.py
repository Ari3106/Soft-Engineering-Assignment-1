import sys

from pathlib import Path

import streamlit as st

from pyswip import Prolog


# ============================================================
# PROJECT PATHS
# ============================================================

SCRIPT_DIRECTORY = (
    Path(__file__)
    .resolve()
    .parent
)


PROJECT_ROOT = (
    SCRIPT_DIRECTORY
    .parent
)


# Allow this file to import ask_questions.py
sys.path.insert(
    0,
    str(
        SCRIPT_DIRECTORY
    )
)


from ask_questions import answer_question


FACTS_FILE = (
    PROJECT_ROOT
    / "prolog"
    / "generated_facts.pl"
)


RULES_FILE = (
    PROJECT_ROOT
    / "prolog"
    / "rules.pl"
)


# ============================================================
# PAGE SETTINGS
# ============================================================

st.set_page_config(

    page_title=
        "Syllabus GPT",

    page_icon="📚",

    layout="centered"
)


# ============================================================
# LOAD PROLOG
# ============================================================

@st.cache_resource
def load_prolog():

    prolog = Prolog()


    prolog.consult(

        str(
            FACTS_FILE.resolve()
        )
    )


    prolog.consult(

        str(
            RULES_FILE.resolve()
        )
    )


    return prolog


# ============================================================
# HEADER
# ============================================================

st.title(
    "📚 Syllabus GPT"
)


st.write(
    "Ask questions about course syllabi, "
    "professors, schedules, office hours, "
    "prerequisites, policies, grades, "
    "and course events."
)


# ============================================================
# CHECK KNOWLEDGE BASE
# ============================================================

if not FACTS_FILE.exists():

    st.error(
        "The generated Prolog knowledge base "
        "was not found."
    )


    st.code(
        "python scripts/build_knowledge_base.py "
        "output/class_schedule.csv "
        "output/office_hours.csv "
        "data/faculty_info.txt "
        "data/syllabi/appolo_tankeh_syllabus_facts.txt "
        "prolog/generated_facts.pl"
    )


    st.stop()


if not RULES_FILE.exists():

    st.error(
        "prolog/rules.pl was not found."
    )


    st.stop()


prolog = load_prolog()


# ============================================================
# CHAT HISTORY
# ============================================================

if (
    "messages"
    not in st.session_state
):

    st.session_state.messages = []


for message in (
    st.session_state.messages
):

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# ============================================================
# USER QUESTION
# ============================================================

question = st.chat_input(
    "Ask a syllabus question..."
)


if question:

    # Save user question.

    st.session_state.messages.append({

        "role":
            "user",

        "content":
            question
    })


    with st.chat_message(
        "user"
    ):

        st.markdown(
            question
        )


    # Ask the existing Prolog knowledge system.

    answer = answer_question(
        prolog,
        question
    )


    # Save assistant response.

    st.session_state.messages.append({

        "role":
            "assistant",

        "content":
            answer
    })


    with st.chat_message(
        "assistant"
    ):

        st.markdown(
            answer
        )