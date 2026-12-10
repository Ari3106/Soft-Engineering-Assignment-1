#!/usr/bin/env python3
"""
queries.py - the collection of Cypher queries Task 3 asks for, each wrapped
in a small Python function that takes an open Neo4j session/connection and
returns plain Python data (lists of dicts) -- never raw driver Record
objects, so callers (including backend/query_service.py) don't need to know
anything about the neo4j driver.

| Question                              | Function                     |
|----------------------------------------|-------------------------------|
| Who teaches COSC 369?                  | find_professors_for_course     |
| What classes does Tankeh teach?        | find_courses_for_professor     |
| When are office hours?                 | find_office_hours              |
| Retrieve course schedules              | find_course_schedule           |
| Retrieve assignments and deadlines     | find_assignments                |
| Retrieve grading policies              | find_policy                     |
| Course <-> prerequisite relationships  | find_prerequisites               |
"""


def find_professors_for_course(conn, course_code):
    """Who teaches <course>? -- traverses Course <-[:TEACHES]- Professor."""
    return conn.query(
        """
        MATCH (p:Professor)-[:TEACHES]->(c:Course {code: $code})
        RETURN DISTINCT p.name AS professor
        ORDER BY p.name
        """,
        {"code": course_code},
    )


def find_courses_for_professor(conn, professor_name):
    """What classes does <professor> teach? -- traverses
    Professor -[:TEACHES]-> Course."""
    return conn.query(
        """
        MATCH (p:Professor {name: $name})-[:TEACHES]->(c:Course)
        RETURN c.code AS code, c.title AS title
        ORDER BY c.code
        """,
        {"name": professor_name},
    )


def find_office_hours(conn, professor_name):
    """When are <professor>'s office hours? -- retrieves connected
    OfficeHour records, and the course each block is held around."""
    return conn.query(
        """
        MATCH (p:Professor {name: $name})-[:HAS_OFFICE_HOUR]->(o:OfficeHour)
        OPTIONAL MATCH (o)-[:FOR_COURSE]->(c:Course)
        RETURN o.day AS day, o.start AS start, o.end AS end,
               coalesce(c.code, "General") AS related_course
        ORDER BY o.day, o.start
        """,
        {"name": professor_name},
    )


def find_office_hours_on_day(conn, day):
    """Which office hours are on <day>? -- retrieves every OfficeHour
    across all professors for that weekday."""
    return conn.query(
        """
        MATCH (p:Professor)-[:HAS_OFFICE_HOUR]->(o:OfficeHour {day: $day})
        OPTIONAL MATCH (o)-[:FOR_COURSE]->(c:Course)
        RETURN p.name AS professor, o.start AS start, o.end AS end,
               coalesce(c.code, "General") AS related_course
        ORDER BY o.start
        """,
        {"day": day},
    )


def find_course_schedule(conn, course_code):
    """When does <course> meet? -- retrieves the Course node's own
    days/start/end/room properties."""
    return conn.query(
        """
        MATCH (c:Course {code: $code})
        RETURN c.code AS code, c.title AS title, c.days AS days,
               c.start AS start, c.end AS end, c.room AS room
        """,
        {"code": course_code},
    )


def find_assignments(conn, course_code):
    """What assignments/deadlines does <course> have? -- retrieves
    Assignment nodes connected via HAS_EVENT."""
    return conn.query(
        """
        MATCH (c:Course {code: $code})-[:HAS_EVENT]->(a:Assignment)
        RETURN a.name AS name, a.due_date AS due_date
        ORDER BY a.name
        """,
        {"code": course_code},
    )


def find_policy(conn, course_code, policy_type=None):
    """What are the grading/attendance/... policies for <course>? --
    retrieves Policy nodes connected via HAS_POLICY. Pass policy_type
    (e.g. "grading") to filter to one policy, or leave it None for all."""
    if policy_type:
        return conn.query(
            """
            MATCH (c:Course {code: $code})-[:HAS_POLICY]->(p:Policy {type: $policy_type})
            RETURN p.type AS type, p.text AS text
            """,
            {"code": course_code, "policy_type": policy_type.lower()},
        )

    return conn.query(
        """
        MATCH (c:Course {code: $code})-[:HAS_POLICY]->(p:Policy)
        RETURN p.type AS type, p.text AS text
        ORDER BY p.type
        """,
        {"code": course_code},
    )


def find_prerequisites(conn, course_code, indirect=False):
    """Course <-> prerequisite relationships. With indirect=False, returns
    only the course's direct PREREQUISITE edges. With indirect=True, uses a
    variable-length path (Neo4j's own transitive-closure mechanism, the
    graph-database analogue of the recursive Datalog/Prolog rules used
    elsewhere in this project) to also return prerequisites-of-prerequisites."""
    if indirect:
        return conn.query(
            """
            MATCH (c:Course {code: $code})-[:PREREQUISITE*1..]->(p:Course)
            RETURN DISTINCT p.code AS prerequisite
            ORDER BY p.code
            """,
            {"code": course_code},
        )

    return conn.query(
        """
        MATCH (c:Course {code: $code})-[:PREREQUISITE]->(p:Course)
        RETURN p.code AS prerequisite
        ORDER BY p.code
        """,
        {"code": course_code},
    )
