#!/usr/bin/env python3
"""
neo4j_loader.py - loads the same structured syllabus/schedule information
that build_knowledge_base.py turns into Prolog facts into Neo4j instead
(Task 2).

Every write below is a MERGE keyed on the node's unique identifier (course
code, professor name, a synthetic composite id for office hours/policies/
assignments, etc.), so re-running this script against updated source files
updates existing nodes instead of creating duplicates.

Usage:

    python -m graph.neo4j_loader \
        output/class_schedule.csv \
        output/office_hours.csv \
        data/faculty_info.txt \
        data/syllabi/appolo_tankeh_syllabus_facts.txt
"""
import csv
import sys
from pathlib import Path

from graph.neo4j_connection import Neo4jConnection
from graph.schema import apply_constraints

DAY_LETTERS = {
    "M": "Monday",
    "T": "Tuesday",
    "W": "Wednesday",
    "R": "Thursday",
    "F": "Friday",
}


# ============================================================
# CLASS SCHEDULE -> Course, Professor, TEACHES
# ============================================================

def load_class_schedule(conn, filename):
    print(f"Loading class schedule into Neo4j: {filename}")

    with open(filename, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            conn.write(
                """
                MERGE (c:Course {code: $code})
                SET c.title = $title, c.days = $days,
                    c.start = $start, c.end = $end, c.room = $room
                MERGE (p:Professor {name: $instructor})
                MERGE (p)-[:TEACHES]->(c)
                """,
                {
                    "code": row["Code"].strip(),
                    "title": row["Title"].strip(),
                    "days": row["Days"].strip().upper(),
                    "start": row["Start"].strip(),
                    "end": row["End"].strip(),
                    "room": row["Room"].strip(),
                    "instructor": row["Instructor"].strip(),
                },
            )


# ============================================================
# OFFICE HOURS -> OfficeHour, HAS_OFFICE_HOUR, FOR_COURSE
# ============================================================

def load_office_hours(conn, filename):
    print(f"Loading office hours into Neo4j: {filename}")

    with open(filename, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            instructor = row["Instructor"].strip()
            day = row["Day"].strip()
            start = row["Start"].strip()
            end = row["End"].strip()
            related_course = row["RelatedCourse"].strip() or "General"

            oh_id = f"{instructor}|{day}|{start}|{end}|{related_course}"

            conn.write(
                """
                MERGE (p:Professor {name: $instructor})
                MERGE (o:OfficeHour {id: $oh_id})
                SET o.day = $day, o.start = $start, o.end = $end
                MERGE (p)-[:HAS_OFFICE_HOUR]->(o)
                """,
                {
                    "instructor": instructor,
                    "oh_id": oh_id,
                    "day": day,
                    "start": start,
                    "end": end,
                },
            )

            if related_course != "General":
                conn.write(
                    """
                    MATCH (o:OfficeHour {id: $oh_id})
                    MERGE (c:Course {code: $course_code})
                    MERGE (o)-[:FOR_COURSE]->(c)
                    """,
                    {"oh_id": oh_id, "course_code": related_course},
                )


# ============================================================
# FACULTY INFORMATION -> Professor, Department, BELONGS_TO
# ============================================================

def load_faculty_information(conn, filename):
    print(f"Loading faculty information into Neo4j: {filename}")

    with open(filename, encoding="utf-8") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            fields = [field.strip() for field in line.split("|")]
            if len(fields) != 5:
                print(f"Warning: faculty line {line_number} has {len(fields)} fields instead of 5.")
                continue

            name, department, weekly_hours, office_room, preferred_days = fields

            try:
                weekly_hours = int(weekly_hours)
            except ValueError:
                print(f"Warning: invalid office-hour requirement for {name}.")
                continue

            preferred_day_names = [
                DAY_LETTERS[letter]
                for letter in preferred_days.upper()
                if letter in DAY_LETTERS
            ]

            conn.write(
                """
                MERGE (p:Professor {name: $name})
                SET p.office_room = $office_room,
                    p.required_office_hours = $weekly_hours,
                    p.preferred_days = $preferred_days
                MERGE (d:Department {name: $department})
                MERGE (p)-[:BELONGS_TO]->(d)
                """,
                {
                    "name": name,
                    "office_room": office_room,
                    "weekly_hours": weekly_hours,
                    "preferred_days": preferred_day_names,
                    "department": department,
                },
            )


# ============================================================
# SYLLABUS FACTS -> Syllabus, Policy, Assignment, PREREQUISITE
# ============================================================

def load_syllabus_information(conn, filename):
    syllabus_file = Path(filename)
    print(f"Loading syllabus facts into Neo4j: {filename}")

    if not syllabus_file.exists():
        print("Warning: syllabus facts file does not exist.")
        return

    with syllabus_file.open(encoding="utf-8") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            fact_type = line.split("|", 1)[0].strip().upper()

            try:
                if fact_type == "COURSE":
                    _, course, title = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        """
                        MERGE (c:Course {code: $course})
                        SET c.title = $title
                        MERGE (s:Syllabus {course_code: $course})
                        MERGE (c)-[:HAS_SYLLABUS]->(s)
                        """,
                        {"course": course, "title": title},
                    )

                elif fact_type == "INSTRUCTOR":
                    _, professor, course = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        """
                        MERGE (p:Professor {name: $professor})
                        MERGE (c:Course {code: $course})
                        MERGE (p)-[:TEACHES]->(c)
                        """,
                        {"professor": professor, "course": course},
                    )

                elif fact_type == "EMAIL":
                    _, professor, email = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        "MERGE (p:Professor {name: $professor}) SET p.email = $email",
                        {"professor": professor, "email": email},
                    )

                elif fact_type == "OFFICE":
                    _, professor, office = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        "MERGE (p:Professor {name: $professor}) SET p.office = $office",
                        {"professor": professor, "office": office},
                    )

                elif fact_type == "CLASS_TIME":
                    _, course, days, start, end = [p.strip() for p in line.split("|", 4)]
                    conn.write(
                        """
                        MERGE (c:Course {code: $course})
                        SET c.days = $days, c.start = $start, c.end = $end
                        """,
                        {"course": course, "days": days.upper(), "start": start, "end": end},
                    )

                elif fact_type == "OFFICE_HOURS":
                    _, professor, days, start, end = [p.strip() for p in line.split("|", 4)]
                    for letter in days.upper():
                        day = DAY_LETTERS.get(letter)
                        if day is None:
                            continue
                        oh_id = f"{professor}|{day}|{start}|{end}|syllabus"
                        conn.write(
                            """
                            MERGE (p:Professor {name: $professor})
                            MERGE (o:OfficeHour {id: $oh_id})
                            SET o.day = $day, o.start = $start, o.end = $end
                            MERGE (p)-[:HAS_OFFICE_HOUR]->(o)
                            """,
                            {"professor": professor, "oh_id": oh_id, "day": day, "start": start, "end": end},
                        )

                elif fact_type == "PREREQUISITE":
                    _, course, prerequisite = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        """
                        MERGE (c:Course {code: $course})
                        MERGE (pre:Course {code: $prerequisite})
                        MERGE (c)-[:PREREQUISITE]->(pre)
                        """,
                        {"course": course, "prerequisite": prerequisite},
                    )

                elif fact_type == "DESCRIPTION":
                    _, course, description = [p.strip() for p in line.split("|", 2)]
                    conn.write(
                        "MERGE (c:Course {code: $course}) SET c.description = $description",
                        {"course": course, "description": description},
                    )

                elif fact_type == "POLICY":
                    _, course, policy, policy_text = [p.strip() for p in line.split("|", 3)]
                    policy = policy.lower()
                    policy_key = f"{course}|{policy}"
                    conn.write(
                        """
                        MERGE (c:Course {code: $course})
                        MERGE (p:Policy {key: $policy_key})
                        SET p.course = $course, p.type = $policy, p.text = $policy_text
                        MERGE (c)-[:HAS_POLICY]->(p)
                        """,
                        {"course": course, "policy_key": policy_key, "policy": policy, "policy_text": policy_text},
                    )

                elif fact_type == "EVENT":
                    _, course, event, event_date = [p.strip() for p in line.split("|", 3)]
                    event = event.lower()
                    event_key = f"{course}|{event}"
                    conn.write(
                        """
                        MERGE (c:Course {code: $course})
                        MERGE (a:Assignment {key: $event_key})
                        SET a.name = $event, a.due_date = $event_date, a.course = $course
                        MERGE (c)-[:HAS_EVENT]->(a)
                        """,
                        {"course": course, "event_key": event_key, "event": event, "event_date": event_date},
                    )

                else:
                    print(f"Warning: unknown syllabus fact type '{fact_type}' on line {line_number}.")

            except ValueError:
                print(f"Warning: malformed syllabus fact on line {line_number}: {line}")


# ============================================================
# MAIN
# ============================================================

def main():
    if len(sys.argv) != 5:
        print()
        print("Usage:")
        print(
            "python -m graph.neo4j_loader "
            "<class_schedule.csv> <office_hours.csv> "
            "<faculty_info.txt> <syllabus_facts.txt>"
        )
        print()
        return 1

    class_file, office_file, faculty_file, syllabus_file = sys.argv[1:5]

    with Neo4jConnection() as conn:
        conn.verify()
        with conn.session() as session:
            apply_constraints(session)

        load_class_schedule(conn, class_file)
        load_office_hours(conn, office_file)
        load_faculty_information(conn, faculty_file)
        load_syllabus_information(conn, syllabus_file)

    print()
    print("Neo4j load complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
