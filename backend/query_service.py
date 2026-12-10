#!/usr/bin/env python3
"""
query_service.py - the single interface between Person 1's chatbot/NLP
layer and Person 2's backend (Task 6).

Person 1's code should only ever call the functions below. It should never
import pyswip, the neo4j driver, or anything from graph/ or prolog/
directly -- that way either backend can be upgraded, reconfigured, or taken
offline without Person 1 having to change anything.

Every function returns the same dictionary shape, agreed with Person 1:

    Found:
        {
            "found": True,
            "answer": "Professor Tankeh teaches COSC 369.",
            "source": "neo4j" | "prolog",
            "reasoning": None,
        }

    Not found:
        {
            "found": False,
            "answer": None,
            "source": "neo4j" | "prolog" | "none",
            "reasoning": "No matching information found.",
        }

Neo4j is used when it is reachable (NEO4J_PASSWORD set and the server
answers); otherwise every function transparently falls back to the Prolog
knowledge base, which this project always generates locally. Either way,
Person 1 gets the same dictionary back and never sees the difference.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GENERATED_FACTS = ROOT / "prolog" / "generated_facts.pl"
RULES_FILE = ROOT / "prolog" / "rules.pl"


# ============================================================
# RESPONSE HELPERS
# ============================================================

def _found(answer, source, reasoning=None):
    return {"found": True, "answer": answer, "source": source, "reasoning": reasoning}


def _not_found(source, reasoning="No matching information found."):
    return {"found": False, "answer": None, "source": source, "reasoning": reasoning}


# ============================================================
# PROLOG BACKEND (always available once the knowledge base has
# been generated with `make knowledge`)
# ============================================================

_prolog_engine = None
_prolog_load_error = None


def _text(value):
    if isinstance(value, bytes):
        return value.decode("utf-8")
    return str(value)


def _prolog_atom(value):
    value = str(value).strip()
    value = value.replace("\\", "\\\\")
    value = value.replace("'", "\\'")
    return f"'{value}'"


def _get_prolog():
    """Lazily consults the generated facts + rules exactly once per
    process, and remembers if that failed so we don't retry every call."""
    global _prolog_engine, _prolog_load_error

    if _prolog_engine is not None or _prolog_load_error is not None:
        return _prolog_engine

    if not GENERATED_FACTS.exists() or not RULES_FILE.exists():
        _prolog_load_error = (
            f"Prolog knowledge base not found. Run 'make knowledge' first "
            f"(expected {GENERATED_FACTS} and {RULES_FILE})."
        )
        return None

    try:
        from pyswip import Prolog

        engine = Prolog()
        engine.consult(str(GENERATED_FACTS.resolve()))
        engine.consult(str(RULES_FILE.resolve()))
        _prolog_engine = engine
    except Exception as exc:  # pyswip / SWI-Prolog not installed, bad facts, etc.
        _prolog_load_error = f"Could not start the Prolog engine: {exc}"

    return _prolog_engine


def _prolog_query(query):
    """Runs one Prolog query. Returns (results, error) -- error is None on
    success, even if results is an empty list (that just means "not found",
    not a database error)."""
    engine = _get_prolog()
    if engine is None:
        return None, _prolog_load_error

    try:
        return list(engine.query(query)), None
    except Exception as exc:
        return None, f"Prolog query failed: {exc}"


# ============================================================
# NEO4J BACKEND (optional -- used when NEO4J_PASSWORD is set and
# the server answers; falls back to Prolog otherwise)
# ============================================================

_neo4j_conn = None
_neo4j_unavailable_reason = None


def _get_neo4j():
    global _neo4j_conn, _neo4j_unavailable_reason

    if _neo4j_conn is not None or _neo4j_unavailable_reason is not None:
        return _neo4j_conn

    try:
        from graph.neo4j_connection import Neo4jConnection, Neo4jConnectionError

        conn = Neo4jConnection()
        conn.verify()
        _neo4j_conn = conn
    except Exception as exc:  # driver not installed, no password set, server down, ...
        _neo4j_unavailable_reason = str(exc)

    return _neo4j_conn


# ============================================================
# PUBLIC FUNCTIONS
# ============================================================

def search_professor(name):
    """Looks up a professor's department, office, and email."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_courses_for_professor

            rows = conn.query(
                "MATCH (p:Professor {name: $name}) "
                "OPTIONAL MATCH (p)-[:BELONGS_TO]->(d:Department) "
                "RETURN p.name AS name, p.email AS email, "
                "       coalesce(p.office, p.office_room) AS office, "
                "       d.name AS department",
                {"name": name},
            )
            if rows and rows[0]["name"]:
                row = rows[0]
                parts = [f"{name} is a professor"]
                if row.get("department"):
                    parts.append(f"in the {row['department']} department")
                if row.get("office"):
                    parts.append(f"with office {row['office']}")
                if row.get("email"):
                    parts.append(f"({row['email']})")
                return _found(" ".join(parts) + ".", "neo4j")
            return _not_found("neo4j", f"No professor named {name} found.")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    department = None
    office = None
    email = None

    results, error = _prolog_query(f"department({_prolog_atom(name)}, Department)")
    if error:
        return _not_found("prolog", error)
    if results:
        department = _text(results[0]["Department"])

    results, error = _prolog_query(f"syllabus_office({_prolog_atom(name)}, Office)")
    if error:
        return _not_found("prolog", error)
    if not results:
        results, error = _prolog_query(f"office_room({_prolog_atom(name)}, Office)")
        if error:
            return _not_found("prolog", error)
    if results:
        office = _text(results[0]["Office"])

    results, error = _prolog_query(f"syllabus_email({_prolog_atom(name)}, Email)")
    if error:
        return _not_found("prolog", error)
    if results:
        email = _text(results[0]["Email"])

    if department is None and office is None and email is None:
        return _not_found("prolog", f"No professor named {name} found.")

    parts = [f"{name} is a professor"]
    if department:
        parts.append(f"in the {department} department")
    if office:
        parts.append(f"with office {office}")
    if email:
        parts.append(f"({email})")
    return _found(" ".join(parts) + ".", "prolog")


def get_office_hours(professor):
    """Retrieves a professor's office hours."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_office_hours

            rows = find_office_hours(conn, professor)
            if not rows:
                return _not_found("neo4j", f"No office hours found for {professor}.")
            lines = [f"{r['day']}: {r['start']} - {r['end']} ({r['related_course']})" for r in rows]
            return _found("; ".join(lines), "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(
        f"professor_office_hours({_prolog_atom(professor)}, Day, Start, End, Course)"
    )
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No office hours found for {professor}.")

    lines = [
        f"{_text(r['Day']).capitalize()}: {_text(r['Start'])} - {_text(r['End'])} ({_text(r['Course'])})"
        for r in results
    ]
    return _found("; ".join(lines), "prolog")


def get_course_info(code):
    """Retrieves a course's title, meeting days/times, and room."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_course_schedule

            rows = find_course_schedule(conn, code)
            if not rows or not rows[0].get("title"):
                return _not_found("neo4j", f"No course found for {code}.")
            row = rows[0]
            answer = f"{code}: {row['title']}"
            if row.get("days") and row.get("start") and row.get("end"):
                answer += f", meets {row['days']} {row['start']} - {row['end']}"
            if row.get("room"):
                answer += f" in {row['room']}"
            return _found(answer + ".", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"course_title({_prolog_atom(code)}, Title)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No course found for {code}.")

    title = _text(results[0]["Title"])
    return _found(f"{code}: {title}.", "prolog")


def get_assignments(code):
    """Retrieves a course's assignments/events and their due dates."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_assignments

            rows = find_assignments(conn, code)
            if not rows:
                return _not_found("neo4j", f"No assignments found for {code}.")
            lines = [f"{r['name']}: {r['due_date']}" for r in rows]
            return _found("; ".join(lines), "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"syllabus_event({_prolog_atom(code)}, Event, Date)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No assignments found for {code}.")

    lines = [f"{_text(r['Event'])}: {_text(r['Date'])}" for r in results]
    return _found("; ".join(lines), "prolog")


def get_grading_policy(code):
    """Retrieves a course's grading policy text."""
    return _get_policy(code, "grading")


def _get_policy(code, policy_type):
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_policy

            rows = find_policy(conn, code, policy_type)
            if not rows:
                return _not_found("neo4j", f"No {policy_type} policy found for {code}.")
            return _found(rows[0]["text"], "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(
        f"syllabus_policy({_prolog_atom(code)}, {_prolog_atom(policy_type)}, Text)"
    )
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No {policy_type} policy found for {code}.")

    return _found(_text(results[0]["Text"]), "prolog")


def run_reasoning_query(code):
    """Executes a deductive-reasoning query: every prerequisite reachable
    from `code`, direct or indirect, using the recursive transitive-closure
    rule (indirect_prerequisite/2 in Prolog, or the equivalent Neo4j
    variable-length path). This is the function that demonstrates the
    'execute reasoning queries' requirement from Task 6 -- its answer is
    derived, not read off a single stored fact."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_prerequisites

            rows = find_prerequisites(conn, code, indirect=True)
            if not rows:
                return _not_found("neo4j", f"No prerequisites found for {code}.")
            prereqs = sorted({r["prerequisite"] for r in rows})
            return _found(
                f"{code} requires (directly or indirectly): " + ", ".join(prereqs) + ".",
                "neo4j",
                reasoning="Derived via a variable-length PREREQUISITE path (transitive closure).",
            )
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"indirect_prerequisite({_prolog_atom(code)}, Prerequisite)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No prerequisites found for {code}.")

    prereqs = sorted({_text(r["Prerequisite"]) for r in results})
    return _found(
        f"{code} requires (directly or indirectly): " + ", ".join(prereqs) + ".",
        "prolog",
        reasoning="Derived via indirect_prerequisite/2, a recursive rule over prerequisite/2.",
    )


def get_professors_for_course(code):
    """Looks up every professor who teaches a course."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_professors_for_course

            rows = find_professors_for_course(conn, code)
            if not rows:
                return _not_found("neo4j", f"No professor found for {code}.")
            professors = sorted({r["professor"] for r in rows if r.get("professor")})
            return _found(f"{code} is taught by " + ", ".join(professors) + ".", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"teaches_course(Professor, {_prolog_atom(code)})")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No professor found for {code}.")

    professors = sorted({_text(r["Professor"]) for r in results})
    return _found(f"{code} is taught by " + ", ".join(professors) + ".", "prolog")


def get_courses_for_professor(professor):
    """Looks up every course a professor teaches."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_courses_for_professor

            rows = find_courses_for_professor(conn, professor)
            if not rows:
                return _not_found("neo4j", f"No courses found for {professor}.")
            courses = sorted({r["code"] for r in rows if r.get("code")})
            return _found(f"{professor} teaches: " + ", ".join(courses) + ".", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"professor_course({_prolog_atom(professor)}, Course)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No courses found for {professor}.")

    courses = sorted({_text(r["Course"]) for r in results})
    return _found(f"{professor} teaches: " + ", ".join(courses) + ".", "prolog")


def get_office_hours_on_day(day):
    """Looks up every professor's office hours on a specific day."""
    day_name = str(day).capitalize()

    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_office_hours_on_day

            rows = find_office_hours_on_day(conn, day_name)
            if not rows:
                return _not_found("neo4j", f"No office hours found on {day_name}.")
            lines = [
                f"{r['professor']}: {r['start']} - {r['end']} ({r['related_course']})"
                for r in rows
            ]
            return _found(f"Office hours on {day_name}:\n- " + "\n- ".join(lines), "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(
        f"office_hours_on_day({str(day).lower()}, Professor, Start, End, Course)"
    )
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No office hours found on {day_name}.")

    lines = [
        f"{_text(r['Professor'])}: {_text(r['Start'])} - {_text(r['End'])} ({_text(r['Course'])})"
        for r in results
    ]
    return _found(f"Office hours on {day_name}:\n- " + "\n- ".join(lines), "prolog")


def get_professor_office(professor):
    """Looks up a professor's office."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            rows = conn.query(
                "MATCH (p:Professor {name: $name}) "
                "RETURN coalesce(p.office, p.office_room) AS office",
                {"name": professor},
            )
            if not rows or not rows[0].get("office"):
                return _not_found("neo4j", f"No office found for {professor}.")
            return _found(f"{professor}'s office is {rows[0]['office']}.", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"syllabus_office({_prolog_atom(professor)}, Office)")
    if error:
        return _not_found("prolog", error)
    if not results:
        results, error = _prolog_query(f"office_room({_prolog_atom(professor)}, Office)")
        if error:
            return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No office found for {professor}.")

    office = _text(results[0]["Office"])
    return _found(f"{professor}'s office is {office}.", "prolog")


def get_professor_department(professor):
    """Looks up a professor's department."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            rows = conn.query(
                "MATCH (p:Professor {name: $name})-[:BELONGS_TO]->(d:Department) "
                "RETURN d.name AS department",
                {"name": professor},
            )
            if not rows:
                return _not_found("neo4j", f"No department found for {professor}.")
            return _found(f"{professor} is in the {rows[0]['department']} department.", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"department({_prolog_atom(professor)}, Department)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No department found for {professor}.")

    department = _text(results[0]["Department"])
    return _found(f"{professor} is in the {department} department.", "prolog")


def get_professor_email(professor):
    """Looks up a professor's email address."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            rows = conn.query(
                "MATCH (p:Professor {name: $name}) RETURN p.email AS email",
                {"name": professor},
            )
            if not rows or not rows[0].get("email"):
                return _not_found("neo4j", f"No email found for {professor}.")
            return _found(f"{professor}'s email is {rows[0]['email']}.", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"syllabus_email({_prolog_atom(professor)}, Email)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No email found for {professor}.")

    email = _text(results[0]["Email"])
    return _found(f"{professor}'s email is {email}.", "prolog")


def get_prerequisites(code):
    """Looks up the direct prerequisites for a course (not the transitive
    closure -- see run_reasoning_query for that)."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_prerequisites

            rows = find_prerequisites(conn, code, indirect=False)
            if not rows:
                return _not_found("neo4j", f"No prerequisites found for {code}.")
            prerequisites = sorted({r["prerequisite"] for r in rows if r.get("prerequisite")})
            return _found(
                f"The prerequisites listed for {code} are: " + ", ".join(prerequisites) + ".",
                "neo4j",
            )
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"course_prerequisite({_prolog_atom(code)}, Prerequisite)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No prerequisites found for {code}.")

    prerequisites = sorted({_text(r["Prerequisite"]) for r in results})
    return _found(
        f"The prerequisites listed for {code} are: " + ", ".join(prerequisites) + ".",
        "prolog",
    )


def get_description(code):
    """Looks up a course's syllabus description."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            rows = conn.query(
                "MATCH (c:Course {code: $code}) RETURN c.description AS description",
                {"code": code},
            )
            if not rows or not rows[0].get("description"):
                return _not_found("neo4j", f"No description found for {code}.")
            return _found(rows[0]["description"], "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"syllabus_description({_prolog_atom(code)}, Description)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No description found for {code}.")

    return _found(_text(results[0]["Description"]), "prolog")


def get_policy(code, policy_type):
    """Looks up a course policy (attendance, grading, late-work, ...)."""
    return _get_policy(code, policy_type)


def get_event(code, event):
    """Looks up one course event (e.g. midterm, final exam) and its date."""
    event = str(event).lower().strip()

    conn = _get_neo4j()
    if conn is not None:
        try:
            rows = conn.query(
                "MATCH (c:Course {code: $code})-[:HAS_EVENT]->(a:Assignment) "
                "WHERE toLower(a.name) = $event "
                "RETURN a.name AS name, a.due_date AS due_date",
                {"code": code, "event": event},
            )
            if not rows:
                return _not_found("neo4j", f"No date found for {event} in {code}.")
            return _found(f"The {event} for {code} is listed as {rows[0]['due_date']}.", "neo4j")
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(
        f"syllabus_event({_prolog_atom(code)}, {_prolog_atom(event)}, Date)"
    )
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No date found for {event} in {code}.")

    return _found(f"The {event} for {code} is listed as {_text(results[0]['Date'])}.", "prolog")


def get_course_meetings(code):
    """Looks up a course's meeting days and times."""
    conn = _get_neo4j()
    if conn is not None:
        try:
            from graph.queries import find_course_schedule

            rows = find_course_schedule(conn, code)
            if not rows:
                return _not_found("neo4j", f"No meeting time found for {code}.")
            row = rows[0]
            return _found(
                f"{code} meets {row.get('days', '')} {row.get('start', '')} - {row.get('end', '')}.",
                "neo4j",
            )
        except Exception as exc:
            return _not_found("neo4j", f"Neo4j query failed: {exc}")

    results, error = _prolog_query(f"course_meeting({_prolog_atom(code)}, Day, Start, End)")
    if error:
        return _not_found("prolog", error)
    if not results:
        return _not_found("prolog", f"No meeting time found for {code}.")

    lines = [
        f"{_text(r['Day']).capitalize()}: {_text(r['Start'])} - {_text(r['End'])}"
        for r in results
    ]
    return _found(f"{code} meets:\n- " + "\n- ".join(lines), "prolog")


if __name__ == "__main__":
    import json

    print(json.dumps(search_professor("Dr. Appolo Tankeh"), indent=2))
    print(json.dumps(get_office_hours("Dr. Appolo Tankeh"), indent=2))
    print(json.dumps(get_course_info("COSC 369"), indent=2))
    print(json.dumps(get_assignments("COSC 369"), indent=2))
    print(json.dumps(get_grading_policy("COSC 369"), indent=2))
    print(json.dumps(run_reasoning_query("COSC 369"), indent=2))
    print(json.dumps(search_professor("Nobody Real"), indent=2))
