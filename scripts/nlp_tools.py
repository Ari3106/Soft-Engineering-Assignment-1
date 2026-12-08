import re

from rapidfuzz import fuzz


# ============================================================
# INTENTS THAT THE ASSISTANT UNDERSTANDS
# ============================================================

INTENTS = {

    "office_hours_day": [
        "office hours are on",
        "office hours on"
    ],

    "office_hours": [
        "office hours",
        "office hour",
        "availability",
        "available"
    ],

    "who_teaches": [
        "who teaches",
        "instructor for",
        "professor for"
    ],

    "professor_courses": [
        "what classes does",
        "what courses does",
        "classes teach",
        "courses teach"
    ],
"professor_office": [
    "where is office",
    "office location",
    "where is",
    "what is office",
    "office room",
    "professor office",
    "instructor office",
    "office"
],
    "professor_department": [
        "what department",
        "department"
    ],

    "professor_email": [
        "email",
        "contact professor",
        "contact instructor"
    ],

    "prerequisites": [
        "prerequisite",
        "prerequisites",
        "required before"
    ],

    "description": [
        "course description",
        "description"
    ],

    "grading": [
        "grading",
        "grade breakdown",
        "percentage",
        "percent",
        "worth"
    ],

    "policy": [
        "attendance policy",
        "late work policy",
        "device policy",
        "academic integrity",
        "policy"
    ],

    "course_event": [
        "midterm",
        "final exam",
        "project proposal",
        "project presentation",
        "when is"
    ],

    "course_meeting": [
        "when does",
        "class time",
        "meeting time",
        "course schedule",
        "class schedule",
        "schedule",
        "meet"
    ]
}


# ============================================================
# WORDS THAT INDICATE A SYLLABUS QUESTION
# ============================================================

SCOPE_TERMS = [

    "syllabus",
    "course",
    "class",
    "professor",
    "instructor",
    "teacher",

    "office hours",
    "schedule",

    "assignment",
    "homework",
    "project",

    "exam",
    "test",
    "quiz",

    "grade",
    "grading",

    "attendance",
    "late work",
    "policy",

    "textbook",
    "prerequisite",

    "email",
    "contact",

    "room",
    "location",

    "due date",
    "deadline",

    "department"
]


# ============================================================
# SUPPORTED SYLLABUS POLICIES
# ============================================================

POLICIES = {

    "attendance": [
        "attendance",
        "absence",
        "absent",
        "miss class"
    ],

    "late work": [
        "late work",
        "late assignment",
        "late",
        "make up",
        "make-up"
    ],

    "devices": [
        "device",
        "devices",
        "headphone",
        "headphones",
        "phone"
    ],

    "academic integrity": [
        "academic integrity",
        "plagiarism",
        "cheating"
    ],

    "grading": [
        "grading",
        "grade",
        "percentage",
        "percent",
        "worth"
    ]
}


# ============================================================
# COURSE EVENTS
# ============================================================

EVENTS = {

    "midterm": [
        "midterm",
        "mid term"
    ],

    "project proposal and report": [
        "project proposal",
        "proposal",
        "project report"
    ],

    "final project presentation": [
        "final project presentation",
        "project presentation",
        "presentation"
    ],

    "final exam": [
        "final exam",
        "final"
    ]
}


DAYS = [
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday"
]


TITLES = {
    "dr",
    "doctor",
    "prof",
    "professor",
    "mr",
    "mrs",
    "ms"
}


# ============================================================
# BASIC HELPERS
# ============================================================

def _text(value):

    if isinstance(
        value,
        bytes
    ):

        return value.decode(
            "utf-8"
        )

    return str(
        value
    )


def _norm(value):

    value = re.sub(
        r"[^a-z0-9\s]",
        " ",
        str(value).lower()
    )

    return re.sub(
        r"\s+",
        " ",
        value
    ).strip()


def _safe_query(
    prolog,
    query
):

    try:

        return list(
            prolog.query(
                query
            )
        )

    except Exception:

        return []


def _unique(values):

    return sorted(

        {
            str(value).strip()

            for value in values

            if str(value).strip()
        },

        key=str.lower
    )


# ============================================================
# READ PROFESSORS DIRECTLY FROM PROLOG
# ============================================================

def get_known_professors(
    prolog
):

    values = []


    queries = [

        "faculty(Professor)",

        "teaches(Professor, _)",

        "syllabus_instructor("
        "_, Professor)"
    ]


    for query in queries:

        results = _safe_query(
            prolog,
            query
        )


        for result in results:

            if "Professor" in result:

                values.append(

                    _text(
                        result["Professor"]
                    )
                )


    return _unique(
        values
    )


# ============================================================
# READ COURSES DIRECTLY FROM PROLOG
# ============================================================

def get_known_courses(
    prolog
):

    values = []


    queries = [

        "course(Course)",

        "syllabus_course("
        "Course, _)"
    ]


    for query in queries:

        results = _safe_query(
            prolog,
            query
        )


        for result in results:

            if "Course" in result:

                values.append(

                    _text(
                        result["Course"]
                    )
                )


    return _unique(
        values
    )


# ============================================================
# FIND COURSES THAT HAVE SYLLABUS DATA
# ============================================================

def get_syllabus_courses(
    prolog
):

    values = []


    results = _safe_query(
        prolog,
        "has_syllabus_information(Course)"
    )


    for result in results:

        if "Course" in result:

            values.append(

                _text(
                    result["Course"]
                )
            )


    if values:

        return _unique(
            values
        )


    results = _safe_query(
        prolog,
        "syllabus_course(Course, _)"
    )


    for result in results:

        if "Course" in result:

            values.append(

                _text(
                    result["Course"]
                )
            )


    return _unique(
        values
    )


# ============================================================
# CREATE WORD GROUPS FOR FUZZY MATCHING
# ============================================================

def _ngrams(
    text,
    max_size=4
):

    words = _norm(
        text
    ).split()


    return [

        " ".join(
            words[
                index:
                index + size
            ]
        )

        for size in range(
            1,
            min(
                max_size,
                len(words)
            ) + 1
        )

        for index in range(
            len(words)
            - size
            + 1
        )
    ]


# ============================================================
# CREATE POSSIBLE VERSIONS OF AN ENTITY
# ============================================================

def _variants(
    candidate
):

    normal = _norm(
        candidate
    )


    words = [

        word

        for word
        in normal.split()

        if (
            word not in TITLES
            and
            len(word) >= 3
        )
    ]


    variants = {

        normal,

        "".join(
            normal.split()
        )
    }


    # Course codes such as COSC 369
    # should be matched as a whole.
    #
    # This prevents COSC 214 and COSC 369
    # from both matching only because of COSC.

    if not any(
        character.isdigit()

        for character
        in normal
    ):

        variants.update(
            words
        )


        if words:

            variants.add(

                " ".join(
                    words
                )
            )


    return {

        value

        for value
        in variants

        if len(value) >= 3
    }


# ============================================================
# FUZZY ENTITY MATCHING
# ============================================================

def best_entity_match(
    question,
    candidates,
    threshold=74
):

    fragments = _ngrams(
        question
    )


    fragments.append(

        re.sub(
            r"[^a-z0-9]",
            "",
            _norm(question)
        )
    )


    best = None


    for candidate in candidates:

        score = 0

        matched = ""


        for fragment in fragments:

            if len(fragment) < 3:

                continue


            for variant in _variants(
                candidate
            ):

                if variant == fragment:

                    current = 100

                else:

                    current = fuzz.ratio(
                        fragment,
                        variant
                    )


                if current > score:

                    score = current

                    matched = fragment


        if (
            best is None
            or
            score > best["score"]
        ):

            best = {

                "value":
                    candidate,

                "score":
                    round(
                        score,
                        2
                    ),

                "matched_text":
                    matched
            }


    if (
        best
        and
        best["score"] >= threshold
    ):

        return best


    return None


# ============================================================
# FUZZY PHRASE MATCHING
# ============================================================

def _phrase_score(
    question,
    phrase
):

    question_normal = _norm(
        question
    )


    phrase_normal = _norm(
        phrase
    )


    if phrase_normal in question_normal:

        return 100.0


    question_words = (
        question_normal.split()
    )


    phrase_words = (
        phrase_normal.split()
    )


    sizes = {
        len(
            phrase_words
        )
    }


    if len(
        phrase_words
    ) > 1:

        sizes.add(
            len(
                phrase_words
            ) - 1
        )

        sizes.add(
            len(
                phrase_words
            ) + 1
        )


    best = 0


    for size in sizes:

        if (
            size <= 0
            or
            size > len(
                question_words
            )
        ):

            continue


        for index in range(

            len(question_words)
            - size
            + 1
        ):

            fragment = " ".join(

                question_words[
                    index:
                    index + size
                ]
            )


            score = fuzz.ratio(
                fragment,
                phrase_normal
            )


            best = max(
                best,
                score
            )


    return best


# ============================================================
# FIND BEST VALUE FROM PATTERN DICTIONARY
# ============================================================

def _best_from_map(
    question,
    mapping,
    threshold=84
):

    best_value = None

    best_score = 0


    for value, patterns in (
        mapping.items()
    ):

        for pattern in patterns:

            score = _phrase_score(
                question,
                pattern
            )


            if score > best_score:

                best_value = value

                best_score = score


    if best_score >= threshold:

        return best_value


    return None


# ============================================================
# INTENT DETECTION
# ============================================================

def detect_intent(
    question
):

    value = _best_from_map(
        question,
        INTENTS
    )


    if value:

        return value


    return "unknown"


# ============================================================
# POLICY DETECTION
# ============================================================

def detect_policy(
    question
):

    return _best_from_map(
        question,
        POLICIES
    )


# ============================================================
# EVENT DETECTION
# ============================================================

def detect_event(
    question
):

    return _best_from_map(
        question,
        EVENTS
    )


# ============================================================
# DAY DETECTION
# ============================================================

def detect_day(
    question
):

    match = best_entity_match(
        question,
        DAYS,
        threshold=74
    )


    if match:

        return match[
            "value"
        ]


    return None


# ============================================================
# SAFE PROLOG ATOM
# ============================================================

def _quote_atom(
    value
):

    value = str(
        value
    )


    value = value.replace(
        "\\",
        "\\\\"
    )


    value = value.replace(
        "'",
        "\\'"
    )


    return (
        "'"
        +
        value
        +
        "'"
    )


# ============================================================
# FIND COURSE FOR PROFESSOR
# ============================================================

def _course_for_professor(
    prolog,
    professor
):

    query = (

        "professor_course("

        f"{_quote_atom(professor)}, "

        "Course)"
    )


    results = _safe_query(
        prolog,
        query
    )


    courses = _unique(

        _text(
            result["Course"]
        )

        for result
        in results

        if "Course" in result
    )


    if len(courses) == 1:

        return courses[0]


    syllabus_courses = set(

        get_syllabus_courses(
            prolog
        )
    )


    matches = [

        course

        for course
        in courses

        if course in syllabus_courses
    ]


    if len(matches) == 1:

        return matches[0]


    return None


# ============================================================
# FIND PROFESSOR FOR COURSE
# ============================================================

def _professor_for_course(
    prolog,
    course
):

    query = (

        "teaches_course("

        "Professor, "

        f"{_quote_atom(course)})"
    )


    results = _safe_query(
        prolog,
        query
    )


    professors = _unique(

        _text(
            result["Professor"]
        )

        for result
        in results

        if "Professor" in result
    )


    if len(professors) == 1:

        return professors[0]


    return None


# ============================================================
# CHECK IF QUESTION LOOKS SYLLABUS-RELATED
# ============================================================

def _scope_score(
    question
):

    best = 0


    for term in SCOPE_TERMS:

        best = max(

            best,

            _phrase_score(
                question,
                term
            )
        )


    return best


# ============================================================
# MAIN NLP PROCESSOR
# ============================================================

def analyze_question(
    prolog,
    question
):

    # --------------------------------------------------------
    # Find professor names
    # --------------------------------------------------------

    professor_match = best_entity_match(

        question,

        get_known_professors(
            prolog
        )
    )


    # --------------------------------------------------------
    # Find course codes
    # --------------------------------------------------------

    course_match = best_entity_match(

        question,

        get_known_courses(
            prolog
        )
    )


    professor = (

        professor_match[
            "value"
        ]

        if professor_match

        else None
    )


    course = (

        course_match[
            "value"
        ]

        if course_match

        else None
    )


    # --------------------------------------------------------
    # Determine what is being asked
    # --------------------------------------------------------

    intent = detect_intent(
        question
    )


    policy = detect_policy(
        question
    )


    event = detect_event(
        question
    )


    day = detect_day(
        question
    )


    # --------------------------------------------------------
    # Determine what courses have syllabus information
    # --------------------------------------------------------

    syllabus_courses = (
        get_syllabus_courses(
            prolog
        )
    )


    course_intents = {

        "prerequisites",
        "description",
        "grading",
        "policy",
        "course_event",
        "course_meeting"
    }


    # --------------------------------------------------------
    # If there is only one syllabus in the database,
    # we can infer the course when the user leaves it out.
    #
    # Example:
    #
    # "When is the midterm?"
    #
    # can still refer to COSC 369.
    # --------------------------------------------------------

    if (
        course is None
        and
        intent in course_intents
        and
        len(
            syllabus_courses
        ) == 1
    ):

        course = (
            syllabus_courses[0]
        )


    # --------------------------------------------------------
    # Infer course from professor when possible
    # --------------------------------------------------------

    if (
        course is None
        and
        professor is not None
    ):

        course = (
            _course_for_professor(
                prolog,
                professor
            )
        )


    # --------------------------------------------------------
    # Infer professor from course when possible
    # --------------------------------------------------------

    if (
        professor is None
        and
        course is not None
        and
        intent in {

            "office_hours",
            "professor_office",
            "professor_department",
            "professor_email",
            "professor_courses"
        }
    ):

        professor = (
            _professor_for_course(
                prolog,
                course
            )
        )


    # --------------------------------------------------------
    # DOMAIN / SCOPE CHECK
    # --------------------------------------------------------

    scope_score = _scope_score(
        question
    )


    has_known_entity = (

        professor_match is not None

        or

        course_match is not None
    )


    in_scope = (

        intent != "unknown"

        or

        has_known_entity

        or

        scope_score >= 82
    )


    # --------------------------------------------------------
    # WHY DID THE QUESTION PASS/FAIL?
    # --------------------------------------------------------

    if (
        has_known_entity
        and
        intent == "unknown"
    ):

        reason = (
            "known_entity_unsupported"
        )


    elif in_scope:

        reason = (
            "syllabus_question"
        )


    else:

        reason = (
            "out_of_scope"
        )


    # --------------------------------------------------------
    # RECORD TYPO CORRECTIONS
    # --------------------------------------------------------

    corrections = []


    if professor_match:

        typed = (
            professor_match[
                "matched_text"
            ]
        )


        professor_words = (
            _norm(
                professor
            ).split()
        )


        if (
            typed
            and
            typed not in professor_words
        ):

            corrections.append(
                (
                    typed,
                    professor
                )
            )


    if course_match:

        typed = re.sub(
            r"[^a-z0-9]",
            "",
            _norm(
                course_match[
                    "matched_text"
                ]
            )
        )


        canonical = re.sub(
            r"[^a-z0-9]",
            "",
            _norm(
                course
            )
        )


        if (
            typed
            and
            typed != canonical
        ):

            corrections.append(
                (
                    course_match[
                        "matched_text"
                    ],
                    course
                )
            )


    return {

        "in_scope":
            in_scope,

        "reason":
            reason,

        "intent":
            intent,

        "professor":
            professor,

        "course":
            course,

        "day":
            day,

        "policy":
            policy,

        "event":
            event,

        "corrections":
            corrections
    }


# ============================================================
# DISPLAY CORRECTION MESSAGE
# ============================================================

def correction_note(
    request
):

    corrections = request.get(
        "corrections",
        []
    )


    if not corrections:

        return ""


    parts = [

        (
            f"I matched '{typed}' "
            f"to '{corrected}'"
        )

        for typed, corrected
        in corrections
    ]


    return (
        ". ".join(parts)
        +
        ".\n\n"
    )