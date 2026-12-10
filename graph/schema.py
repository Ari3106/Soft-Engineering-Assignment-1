#!/usr/bin/env python3
"""
schema.py - documents and creates the Neo4j graph model (Task 1).

Node labels and the information stored on each one:

    Professor   name, email, office, office_room, required_office_hours
    Course      code, title, days, start, end, room, description
    Syllabus    course_code, semester
    OfficeHour  id, day, start, end
    Assignment  key, name, due_date, course
    Department  name
    Policy      key, course, type, text

Relationships:

    (Professor)-[:TEACHES]->(Course)
    (Professor)-[:HAS_OFFICE_HOUR]->(OfficeHour)
    (OfficeHour)-[:FOR_COURSE]->(Course)
    (Professor)-[:BELONGS_TO]->(Department)
    (Course)-[:HAS_SYLLABUS]->(Syllabus)
    (Course)-[:HAS_POLICY]->(Policy)
    (Course)-[:HAS_EVENT]->(Assignment)
    (Course)-[:PREREQUISITE]->(Course)

Every node that is identified by a single property gets a uniqueness
constraint below. Neo4j (Community Edition) only supports single-property
uniqueness, so OfficeHour, Assignment, and Policy -- which are naturally
identified by a composite key -- are given a synthetic `id`/`key` string
property built from their composite fields. This is what prevents
re-running the loader from creating duplicate nodes (Task 1 + Task 2).
"""

CONSTRAINTS = [
    "CREATE CONSTRAINT professor_name IF NOT EXISTS "
    "FOR (p:Professor) REQUIRE p.name IS UNIQUE",

    "CREATE CONSTRAINT course_code IF NOT EXISTS "
    "FOR (c:Course) REQUIRE c.code IS UNIQUE",

    "CREATE CONSTRAINT department_name IF NOT EXISTS "
    "FOR (d:Department) REQUIRE d.name IS UNIQUE",

    "CREATE CONSTRAINT office_hour_id IF NOT EXISTS "
    "FOR (o:OfficeHour) REQUIRE o.id IS UNIQUE",

    "CREATE CONSTRAINT assignment_key IF NOT EXISTS "
    "FOR (a:Assignment) REQUIRE a.key IS UNIQUE",

    "CREATE CONSTRAINT policy_key IF NOT EXISTS "
    "FOR (p:Policy) REQUIRE p.key IS UNIQUE",

    "CREATE CONSTRAINT syllabus_course_code IF NOT EXISTS "
    "FOR (s:Syllabus) REQUIRE s.course_code IS UNIQUE",
]


def apply_constraints(session):
    """Creates every constraint in CONSTRAINTS. Safe to call repeatedly --
    each statement is idempotent (IF NOT EXISTS)."""
    for statement in CONSTRAINTS:
        session.run(statement)


def describe_schema() -> str:
    """Returns this module's docstring, for `python -m graph.schema`."""
    return __doc__


if __name__ == "__main__":
    print(describe_schema())
