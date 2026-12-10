#!/usr/bin/env python3

import argparse
import re
import sys
from pathlib import Path

from pyswip import Prolog
from nlp_tools import (
    analyze_question,
    correction_note
)

# ============================================================
# ALLOW SCRIPTS/ TO IMPORT FROM THE PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================
# SHARED BACKEND
#
# These functions try Neo4j first. If Neo4j is unavailable,
# the backend falls back to Prolog. Neither this script nor
# chat_app.py needs to know which one actually answered.
# ============================================================

from backend.query_service import (
    get_professors_for_course,
    get_courses_for_professor,
    get_office_hours,
    get_office_hours_on_day,
    get_professor_office,
    get_professor_department,
    get_professor_email,
    get_prerequisites,
    get_description,
    get_grading_policy,
    get_policy,
    get_event,
    get_course_meetings
)


def normalize_question(question):
    """
    Remove extra spaces and ending punctuation.
    """

    question = question.strip()

    question = re.sub(
        r"\s+",
        " ",
        question
    )

    question = question.rstrip(
        "?.!"
    )

    return question


# ============================================================
# QUESTION INTERPRETER
# ============================================================

def answer_question(
    prolog,
    question
):

    question = normalize_question(
        question
    )


    # --------------------------------------------------------
    # NLP / FUZZY MATCHING
    #
    # Prolog is still passed here so the NLP layer can read the
    # professors and courses that exist in the knowledge base.
    # Answer retrieval itself goes through the shared backend
    # below, not through direct Prolog queries in this file.
    # --------------------------------------------------------

    request = analyze_question(
        prolog,
        question
    )


    prefix = correction_note(
        request
    )


    # --------------------------------------------------------
    # OUTSIDE OF THE SYLLABUS DOMAIN
    # --------------------------------------------------------

    if not request[
        "in_scope"
    ]:

        return (
            "I cannot answer that question because "
            "it is outside the syllabus knowledge base. "
            "I can only answer questions about course "
            "syllabi, professors, office hours, schedules, "
            "prerequisites, course policies, grades, "
            "and course events."
        )


    # --------------------------------------------------------
    # A PROFESSOR OR COURSE WAS RECOGNIZED,
    # BUT THE USER ASKED FOR UNSUPPORTED INFORMATION.
    #
    # Example:
    #
    # What car does Tankeh drive?
    # --------------------------------------------------------

    if (
        request["reason"]
        ==
        "known_entity_unsupported"
    ):

        return (
            prefix
            +
            "I recognize the professor or course "
            "you mentioned, but the information you "
            "asked for is not available in the syllabus "
            "knowledge base. I can only answer questions "
            "using the available syllabus, faculty, "
            "schedule, and office-hour information."
        )


    intent = request[
        "intent"
    ]


    professor = request[
        "professor"
    ]


    course = request[
        "course"
    ]


    day = request[
        "day"
    ]


    policy = request[
        "policy"
    ]


    event = request[
        "event"
    ]


    # --------------------------------------------------------
    # RESULT RETURNED BY THE SHARED BACKEND
    #
    # Every branch below calls into backend/query_service.py,
    # which tries Neo4j first and falls back to Prolog. This
    # file never queries Prolog directly for an answer.
    # --------------------------------------------------------

    result = None

    if (
        intent == "who_teaches"
        and
        course
    ):

        result = get_professors_for_course(
            course
        )

    elif (
        intent == "professor_courses"
        and
        professor
    ):

        result = get_courses_for_professor(
            professor
        )

    elif (
        intent == "office_hours"
        and
        professor
    ):

        result = get_office_hours(
            professor
        )

    elif (
        intent == "office_hours_day"
        and
        day
    ):

        result = get_office_hours_on_day(
            day
        )

    elif (
        intent == "professor_office"
        and
        professor
    ):

        result = get_professor_office(
            professor
        )

    elif (
        intent == "professor_department"
        and
        professor
    ):

        result = get_professor_department(
            professor
        )

    elif (
        intent == "professor_email"
        and
        professor
    ):

        result = get_professor_email(
            professor
        )

    elif (
        intent == "prerequisites"
        and
        course
    ):

        result = get_prerequisites(
            course
        )

    elif (
        intent == "description"
        and
        course
    ):

        result = get_description(
            course
        )

    elif (
        intent == "grading"
        and
        course
    ):

        result = get_grading_policy(
            course
        )

    elif (
        intent == "policy"
        and
        course
        and
        policy
    ):

        result = get_policy(
            course,
            policy
        )

    elif (
        intent == "course_event"
        and
        course
        and
        event
    ):

        result = get_event(
            course,
            event
        )

    elif (
        intent == "course_meeting"
        and
        course
    ):

        result = get_course_meetings(
            course
        )


    # --------------------------------------------------------
    # QUESTION IS SYLLABUS-RELATED,
    # BUT WE CANNOT FIND THE REQUESTED DETAIL.
    # --------------------------------------------------------

    if result is None:

        return (
            prefix
            +
            "That question appears to be related "
            "to the course or syllabus, but I could "
            "not find enough information in the "
            "available knowledge base to answer it."
        )

    if result["found"]:

        return (
            prefix
            +
            result["answer"]
        )

    return (
        prefix
        +
        (
            result.get("reasoning")
            or
            "I could not find that information "
            "in the available knowledge base."
        )
    )

# HELP MENU
# ============================================================

def show_help():

    print()
    print("Example questions:")
    print()

    print("  Who teaches COSC 369?")

    print(
        "  What classes does "
        "Adedoyin, Anthony teach?"
    )

    print(
        "  When are Dr. Appolo Tankeh's "
        "office hours?"
    )

    print(
        "  Which office hours are on Wednesday?"
    )

    print(
        "  Where is Dr. Appolo Tankeh's office?"
    )

    print(
        "  What is the email for "
        "Dr. Appolo Tankeh?"
    )

    print(
        "  What are the prerequisites "
        "for COSC 369?"
    )

    print(
        "  What is the attendance policy "
        "for COSC 369?"
    )

    print(
        "  What is the course description "
        "for COSC 369?"
    )

    print(
        "  When is the midterm for COSC 369?"
    )

    print(
        "  When does COSC 369 meet?"
    )

    print()


# ============================================================
# DEMO
# ============================================================

def run_demo(
    prolog
):

    questions = [

        "Who teaches COSC 369?",

        (
            "When are Dr. Appolo Tankeh's "
            "office hours?"
        ),

        (
            "Which office hours are "
            "on Wednesday?"
        ),

        (
            "What are the prerequisites "
            "for COSC 369?"
        ),
    ]


    print()
    print("======================================")
    print(" Faculty Schedule Knowledge Demo")
    print("======================================")


    for question in questions:

        print()

        print(
            f"Question: {question}"
        )

        print(
            "Answer:"
        )

        print(
            answer_question(
                prolog,
                question
            )
        )


    print()


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Ask questions about faculty, "
            "courses, office hours, and "
            "syllabus information."
        )
    )


    parser.add_argument(
        "--facts",
        default="prolog/generated_facts.pl",
        help="Path to generated Prolog facts."
    )


    parser.add_argument(
        "--rules",
        default="prolog/rules.pl",
        help="Path to Prolog rules."
    )


    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run automatic demonstration questions."
    )


    args = parser.parse_args()


    facts_file = Path(
        args.facts
    )


    rules_file = Path(
        args.rules
    )


    if not facts_file.exists():

        print(
            f"Error: facts file not found: "
            f"{facts_file}"
        )

        print(
            "Run build_knowledge_base.py first."
        )

        return 1


    if not rules_file.exists():

        print(
            f"Error: rules file not found: "
            f"{rules_file}"
        )

        return 1


    prolog = Prolog()


    # Load generated facts.
    prolog.consult(
        str(
            facts_file.resolve()
        )
    )


    # Load rules.
    prolog.consult(
        str(
            rules_file.resolve()
        )
    )


    if args.demo:

        run_demo(
            prolog
        )

        return 0


    print()
    print("======================================")
    print(" Faculty Schedule Question System")
    print("======================================")
    print()
    print("Type a question.")
    print("Type 'help' for examples.")
    print("Type 'exit' to quit.")
    print()


    while True:

        question = input(
            "Question: "
        ).strip()


        if not question:

            continue


        if question.lower() in {
            "exit",
            "quit"
        }:

            print(
                "Goodbye."
            )

            break


        if question.lower() == "help":

            show_help()

            continue


        print()

        print(
            answer_question(
                prolog,
                question
            )
        )

        print()


    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )