
# Faculty Scheduling, Prolog Knowledge System, and Syllabus GPT

COSC 369 – Software Engineering I

## Overview

This project began as a faculty teaching and office-hours scheduling system written in C.

The original program reads class-schedule information and faculty information, generates teaching schedules and conflict-free office-hour schedules, and creates CSV, text, and Excel output files.

The project was later extended with Python, SWI-Prolog, and PySwip to create a searchable knowledge base containing faculty, course, office-hour, and syllabus information.

For the final project, the system has been extended again into a GPT-style syllabus assistant, and the knowledge-storage layer has been extended with a Neo4j graph database and Soufflé Datalog reasoning, alongside the existing Prolog knowledge base.

The current system allows a user to ask natural-language questions about:

- Professors
- Courses
- Teaching assignments
- Office hours
- Office locations
- Professor email addresses
- Departments
- Course schedules
- Course prerequisites
- Course descriptions
- Attendance policies
- Late-work policies
- Device policies
- Academic-integrity policies
- Grading
- Course events and dates

The final-project extension also adds:

- Typo-tolerant questions using RapidFuzz
- Professor and course entity recognition
- Intent recognition
- Syllabus-domain scope checking
- Protection against unsupported answers
- A terminal question interface
- A Streamlit GPT-style chat interface
- A Neo4j graph database covering the same information
- Recursive/transitive reasoning in Prolog and in Soufflé Datalog
- A single backend query module (`backend/query_service.py`) that can answer from either Prolog or Neo4j behind one consistent interface

---

# Main Project Features

The project currently contains four connected parts.

## 1. C Faculty Scheduler

The original C program:

- Reads a class schedule
- Reads faculty information
- Generates faculty teaching schedules
- Generates office-hour schedules
- Avoids conflicts between classes and office hours
- Writes schedule information to text and CSV files
- Produces an Excel workbook using Python

## 2. Prolog Knowledge System

The Prolog extension:

- Converts generated schedule information into Prolog facts
- Adds available syllabus information
- Uses Prolog rules for querying and deductive reasoning, including recursive/transitive rules (see "Prolog Knowledge System" below)
- Allows questions to be asked through Python using PySwip

## 3. Neo4j Graph Database and Datalog Reasoning

The knowledge-storage extension:

- Models the same faculty/course/syllabus information as a Neo4j graph (`graph/`)
- Loads it with idempotent `MERGE` writes, so reloading never creates duplicates
- Exposes a library of ready-made Cypher queries (`graph/queries.py`)
- Demonstrates the same kind of recursive/transitive reasoning in Soufflé Datalog (`reasoning/datalog/`)
- Is reachable through `backend/query_service.py`, a single Python module that returns one consistent response shape regardless of which backend answered

## 4. Syllabus GPT

The final-project extension:

- Accepts more natural questions
- Handles spelling mistakes
- Recognizes professors and courses
- Determines the user's intent
- Rejects unrelated questions
- Avoids inventing information that is not available
- Provides a GPT-style browser interface using Streamlit

---

# System Architecture

The same source data flows into two knowledge backends, and the chat system answers through both:

```text
Class Schedule
Faculty Information
Syllabus Information
        |
        v
    C Scheduler
        |
        +--------------------------+
        |                          |
        v                          v
class_schedule.csv          office_hours.csv
        |                          |
        +------------+-------------+
                     |
          +----------+----------+
          |                     |
          v                     v
 build_knowledge_base.py   graph/neo4j_loader.py
          |                     |
          v                     v
   generated_facts.pl        Neo4j graph
         +
      rules.pl
          |
          v
   SWI-Prolog / PySwip
          |
    +-----+----------------------------+
    |                                  |
    v                                  v
NLP Processing                backend/query_service.py
------------------------      (tries Neo4j first, falls
RapidFuzz                      back to Prolog; same
Entity Recognition             {found, answer, source,
Intent Recognition              reasoning} response
Scope Checking                  either way)
    |                                  |
    +----------------+-----------------+
                     |
                     v
             ask_questions.py
                     |
             +-------+-------+
             |               |
             v               v
       Terminal Chat    Streamlit Chat
                         Syllabus GPT
```

The NLP layer (`nlp_tools.py`) keeps its own direct Prolog connection -- it only uses it to discover which professors and courses exist, so entity recognition stays accurate as the knowledge base grows. Answer retrieval is separate: once `nlp_tools.py` has identified the question's intent, professor, and course, `ask_questions.py` passes that straight to `backend/query_service.py`, which tries Neo4j first and transparently falls back to Prolog. Neither `ask_questions.py` nor `chat_app.py` needs to know which backend actually answered.

---

# Project Structure

```text
Soft-Engineering-Assignment-1/
│
├── data/
│   ├── class_schedule.txt
│   ├── faculty_info.txt
│   │
│   └── syllabi/
│       ├── Sept1_28_Syllabus_COSC 369-Software Engineering- - Dr. Tankeh updated.docx
│       └── appolo_tankeh_syllabus_facts.txt
│
├── include/
│
├── src/
│   ├── course.c
│   ├── faculty.c
│   ├── main.c
│   ├── parser.c
│   └── scheduler.c
│
├── scripts/
│   ├── ask_questions.py
│   ├── build_knowledge_base.py
│   ├── chat_app.py
│   ├── csv_to_excel.py
│   └── nlp_tools.py
│
├── prolog/
│   ├── rules.pl
│   └── generated_facts.pl
│
├── graph/
│   ├── schema.py
│   ├── neo4j_connection.py
│   ├── neo4j_loader.py
│   └── queries.py
│
├── reasoning/
│   └── datalog/
│       ├── generate_facts.py
│       ├── professors.dl
│       ├── courses.dl
│       └── relationships.dl
│
├── backend/
│   └── query_service.py
│
├── output/
│   ├── class_schedule.csv
│   ├── faculty_schedule.xlsx
│   ├── office_hours.csv
│   └── schedule_report.txt
│
├── .gitignore
├── .gitlab-ci.yml
├── Makefile
├── README.md
└── requirements.txt
```

---

# Requirements

The project requires:

- C compiler
- Make
- Python 3
- SWI-Prolog
- PySwip
- openpyxl
- RapidFuzz
- Streamlit
- neo4j (Python driver) -- only needed to use the Neo4j backend
- Soufflé -- only needed to run the Datalog examples

The Python dependencies are listed in:

```text
requirements.txt
```

The file should contain:

```text
openpyxl
pyswip
rapidfuzz
streamlit
neo4j
```

Install them with:

```bash
python -m pip install -r requirements.txt
```

On Windows, the Python launcher can also be used:

```bash
py -m pip install -r requirements.txt
```

Soufflé is installed separately (it is a standalone compiler, not a Python package). On macOS with Homebrew:

```bash
brew install souffle
```

See the [Soufflé documentation](https://souffle-lang.github.io/install) for other platforms.

---

# SWI-Prolog Requirement

SWI-Prolog must be installed separately because PySwip communicates with SWI-Prolog.

Python and SWI-Prolog should use matching architectures.

For example:

```text
Python:       64-bit
SWI-Prolog:   64-bit
```

Check SWI-Prolog with:

```bash
swipl --version
```

Check Python architecture with:

```bash
python -c "import struct; print(struct.calcsize('P') * 8)"
```

Test PySwip with:

```bash
python -c "from pyswip import Prolog; p=Prolog(); print(list(p.query('X = 5')))"
```

A successful result should look similar to:

```text
[{'X': 5}]
```

---

# Recommended Windows Virtual Environment

Create a virtual environment from the project root:

```powershell
py -3.12 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

The terminal should begin with:

```text
(.venv)
```

Check the active Python:

```powershell
python --version
```

```powershell
python -c "import sys; print(sys.executable)"
```

The executable should point to the `.venv` directory.

Install the requirements:

```powershell
python -m pip install -r requirements.txt
```

The `.venv` directory should not be committed to Git.

---

# Original Input Files

The C scheduler uses:

```text
data/class_schedule.txt
data/faculty_info.txt
```

These files are used to generate faculty teaching schedules and office hours.

The syllabus information is not directly read by the C scheduler.

Instead, syllabus information is added later by the Python/Prolog knowledge-system extension and the Neo4j/Datalog extension, which both read the same four source files: the two CSVs the C scheduler produces, `data/faculty_info.txt`, and `data/syllabi/appolo_tankeh_syllabus_facts.txt`.

---

# Generated Output

The scheduler creates:

```text
output/class_schedule.csv
output/office_hours.csv
output/schedule_report.txt
```

The Python Excel helper creates:

```text
output/faculty_schedule.xlsx
```

The Prolog knowledge-base builder creates:

```text
prolog/generated_facts.pl
```

The Datalog fact generator creates:

```text
reasoning/datalog/professors.dl
reasoning/datalog/courses.dl
```

Running the Datalog programs creates:

```text
reasoning/datalog/output/*.csv
```

`generated_facts.pl`, `professors.dl`, `courses.dl`, and everything under `reasoning/datalog/output/` are generated automatically and should not normally be edited manually.

---

# Building the C Project

From the project root, run:

```bash
make
```

This compiles the C source files.

The project uses a static library for the scheduler modules.

The main scheduler executable is then linked against that library.

---

# Running the Original Scheduler

## Windows

```bash
make run PYTHON=py
```

## macOS or Linux

```bash
make run PYTHON=python3
```

This:

1. Builds the project if necessary.
2. Runs the scheduler.
3. Generates the text output.
4. Generates the CSV output.
5. Creates the Excel workbook.

---

# Generating the Prolog Knowledge Base

The knowledge-base builder combines:

```text
output/class_schedule.csv
output/office_hours.csv
data/faculty_info.txt
data/syllabi/appolo_tankeh_syllabus_facts.txt
```

and generates:

```text
prolog/generated_facts.pl
```

The command can be run directly with:

```bash
python scripts/build_knowledge_base.py output/class_schedule.csv output/office_hours.csv data/faculty_info.txt data/syllabi/appolo_tankeh_syllabus_facts.txt prolog/generated_facts.pl
```

The Makefile can also be used.

## Windows

```bash
make knowledge PYTHON=py
```

## macOS or Linux

```bash
make knowledge PYTHON=python3
```

---

# Current Syllabus Information

The current project contains syllabus information for:

```text
COSC 369 - Software Engineering I
Dr. Appolo Tankeh
```

The extracted syllabus facts are stored in:

```text
data/syllabi/appolo_tankeh_syllabus_facts.txt
```

The currently stored information includes:

- Course title
- Professor
- Professor email
- Professor office
- Office hours
- Prerequisites (including a two-step chain -- COSC 369 requires COSC 214/COSC 330, which each require COSC 101 -- used to demonstrate transitive reasoning)
- Course description
- Attendance policy
- Late-work policy
- Device policy
- Academic-integrity policy
- Grading information
- Midterm date
- Project proposal/report date
- Final-project presentation date
- Final-exam date

The system only answers using information that is available in the knowledge base.

---

# Prolog Knowledge System

The knowledge system uses:

```text
prolog/generated_facts.pl
```

and:

```text
prolog/rules.pl
```

The facts contain the stored information.

The rules determine how the information can be queried, including rules that derive information which is not stored as a single fact anywhere.

Examples of facts include:

```prolog
teaches('Dr. Appolo Tankeh', 'COSC 369').
```

```prolog
syllabus_office(
    'Dr. Appolo Tankeh',
    'CS 108'
).
```

```prolog
syllabus_email(
    'Dr. Appolo Tankeh',
    'atankeh@bowiestate.edu'
).
```

```prolog
prerequisite(
    'COSC 369',
    'COSC 214'
).
```

```prolog
prerequisite(
    'COSC 369',
    'COSC 330'
).
```

Example rules that look a fact up directly:

```prolog
teaches_course(Professor, Course) :-
    teaches(Professor, Course).
```

```prolog
course_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Prerequisite).
```

Example rules that derive something no single fact states:

```prolog
% Recursive, transitive closure over prerequisite/2 -- true for any
% prerequisite reachable through a chain of courses, not just a direct one.
indirect_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Prerequisite).

indirect_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Middle),
    indirect_prerequisite(Middle, Prerequisite).
```

```prolog
% Two faculty members in the same department -- derived by joining
% department/2 with itself.
colleague(ProfessorA, ProfessorB) :-
    department(ProfessorA, Department),
    department(ProfessorB, Department),
    ProfessorA \= ProfessorB.
```

```prolog
% Two professors who teach the same course code.
shares_course(ProfessorA, ProfessorB, Course) :-
    teaches(ProfessorA, Course),
    teaches(ProfessorB, Course),
    ProfessorA \= ProfessorB.
```

```prolog
% Whether a professor has office hours on a given day for a given course.
professor_available_at(Professor, Day, Course) :-
    office_hour(Professor, Day, _, _, Course).
```

For example, `indirect_prerequisite('COSC 369', X)` finds `COSC 214`, `COSC 330`, and `COSC 101` -- `COSC 101` is two steps away and is not stored as a direct prerequisite of `COSC 369` anywhere.

---

# Running the Terminal Question System

Run:

```bash
python scripts/ask_questions.py
```

The program displays:

```text
======================================
 Faculty Schedule Question System
======================================

Type a question.
Type 'help' for examples.
Type 'exit' to quit.

Question:
```

The terminal system can answer normal-English questions.

Examples include:

```text
Who teaches COSC 369?
```

```text
When are Dr. Appolo Tankeh's office hours?
```

```text
What is the email for Dr. Appolo Tankeh?
```

```text
Where is Dr. Appolo Tankeh's office?
```

```text
What are the prerequisites for COSC 369?
```

```text
What is the attendance policy for COSC 369?
```

```text
What is the course description for COSC 369?
```

```text
When is the midterm for COSC 369?
```

```text
When does COSC 369 meet?
```

Type:

```text
help
```

to display example questions.

Type:

```text
exit
```

to leave the program.

---

# Natural-Language Processing Extension

The final-project extension adds:

```text
scripts/nlp_tools.py
```

This file handles the NLP features used by the assistant.

The NLP layer performs:

- Fuzzy matching
- Typo handling
- Professor recognition
- Course recognition
- Intent recognition
- Policy recognition
- Event recognition
- Day recognition
- Scope checking

Professors and courses are read directly from the Prolog knowledge base.

They are not manually hard-coded into the NLP layer.

This allows the natural-language system to expand as additional information is added to the knowledge base.

---

# Typo Handling with RapidFuzz

RapidFuzz is used to recognize misspelled names and question terms.

For example:

```text
Question:
whn are tanke offce ours
```

The system can recognize:

```text
tanke
```

as:

```text
Dr. Appolo Tankeh
```

The program can then determine that the user is asking about office hours.

Example response:

```text
I matched 'tanke' to 'Dr. Appolo Tankeh'.

Office hours for Dr. Appolo Tankeh:
- Thursday: 10:45 AM - 1:00 PM (COSC 369)
- Tuesday: 10:45 AM - 1:00 PM (COSC 369)
```

This allows users to ask questions without requiring perfect spelling.

---

# Entity Recognition

The NLP system identifies known entities such as professors and courses.

Example:

```text
what email tanke
```

The system identifies:

```text
Professor:
Dr. Appolo Tankeh
```

and determines that the user is asking for an email address.

The Prolog knowledge base is then queried.

Example response:

```text
Dr. Appolo Tankeh's email is atankeh@bowiestate.edu.
```

---

# Intent Recognition

The assistant attempts to determine what type of question the user is asking.

Supported intents include:

- Who teaches a course
- Courses taught by a professor
- Professor office hours
- Office hours on a specific day
- Professor office location
- Professor department
- Professor email
- Course prerequisites
- Course description
- Grading
- Course policy
- Course events
- Course meeting times

Example:

```text
where is tankeh's office
```

The system recognizes the office-location intent.

Example response:

```text
Dr. Appolo Tankeh's office is CS 108.
```

---

# Syllabus Scope Checking

The assistant is intentionally limited to the available academic knowledge base.

A completely unrelated question is rejected.

Example:

```text
Who won the Ravens game?
```

The assistant responds:

```text
I cannot answer that question because it is outside the syllabus knowledge base. I can only answer questions about course syllabi, professors, office hours, schedules, prerequisites, course policies, grades, and course events.
```

This prevents unrelated questions from being sent through the academic knowledge system.

---

# Known Entity but Unsupported Information

The assistant also handles questions that mention a known professor or course but request information that is not available.

Example:

```text
What car does Tankeh drive?
```

The system recognizes Dr. Appolo Tankeh.

However, vehicle information does not exist in the syllabus knowledge base.

The assistant responds:

```text
I recognize the professor or course you mentioned, but the information you asked for is not available in the syllabus knowledge base. I can only answer questions using the available syllabus, faculty, schedule, and office-hour information.
```

This prevents the application from creating or guessing information that is not available in the supplied documents.

---

# GPT-Style Streamlit Interface

The browser-based chat interface is located at:

```text
scripts/chat_app.py
```

Start it with:

```bash
python -m streamlit run scripts/chat_app.py
```

Streamlit normally displays a local address similar to:

```text
http://localhost:8501
```

The application is titled:

```text
Syllabus GPT
```

Users can ask questions directly through the browser.

Example:

```text
User:
Who teaches COSC 369?
```

Response:

```text
COSC 369 is taught by Dr. Appolo Tankeh.
```

Another example:

```text
User:
where is tankeh's office
```

Response:

```text
Dr. Appolo Tankeh's office is CS 108.
```

The Streamlit application uses the same:

- NLP processing
- Prolog facts
- Prolog rules
- PySwip connection

as the terminal application.

---

# Example Final-Project Questions

The following questions can be used to demonstrate the system.

## Normal Syllabus Question

```text
Who teaches COSC 369?
```

## Typo Question

```text
whn are tanke offce ours
```

## Professor Email Question

```text
what email tanke
```

## Office Question

```text
where is tankeh's office
```

## Prerequisite Question

```text
what are the prerequisites for cosc369
```

## Policy Question

```text
what is the attendance policy for COSC 369
```

## Grading Question

```text
what percent is the final exam worth
```

## Course Event Question

```text
when is the midterm
```

## Course Schedule Question

```text
when does cosc369 meet
```

## Out-of-Scope Question

```text
Who won the Ravens game?
```

## Known Professor but Unsupported Information

```text
What car does Tankeh drive?
```

---

# Neo4j Graph Database

`graph/` models the same faculty/course/syllabus information as a graph instead of as Prolog facts.

## Node and relationship model

| Node | Information stored |
| --- | --- |
| Professor | name, email, office, required office hours |
| Course | code, title, days, start/end time, room, description |
| Syllabus | course code, semester |
| OfficeHour | day, start time, end time |
| Assignment | name, due date, course |
| Department | name |
| Policy | course, type (attendance/grading/...), text |

```text
(Professor)-[:TEACHES]->(Course)
(Professor)-[:HAS_OFFICE_HOUR]->(OfficeHour)
(OfficeHour)-[:FOR_COURSE]->(Course)
(Professor)-[:BELONGS_TO]->(Department)
(Course)-[:HAS_SYLLABUS]->(Syllabus)
(Course)-[:HAS_POLICY]->(Policy)
(Course)-[:HAS_EVENT]->(Assignment)
(Course)-[:PREREQUISITE]->(Course)
```

Every node identified by a single property (Professor.name, Course.code, Department.name) has a uniqueness constraint; OfficeHour, Assignment, and Policy are identified by a synthetic composite key built from their fields. This is what makes re-running the loader safe -- it updates existing nodes instead of creating duplicates. The full model and constraints are documented and created in `graph/schema.py`.

## Setting up a Neo4j server

Any of these work:

- **Neo4j Desktop** (GUI, free): create a local database, start it.
- **Docker**: `docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/<password> neo4j:5`
- **Neo4j Aura Free** (hosted, no local install): create a free instance and use the `neo4j+s://...` URI it gives you.

Then export credentials (read by `graph/neo4j_connection.py`):

```bash
export NEO4J_URI=bolt://localhost:7687   # or your Aura URI
export NEO4J_USER=neo4j
export NEO4J_PASSWORD=<your password>
```

## Loading data

```bash
make graph-load
```

This runs `graph/neo4j_loader.py`, which reads the same four source files as the Prolog knowledge-base builder (`output/class_schedule.csv`, `output/office_hours.csv`, `data/faculty_info.txt`, `data/syllabi/appolo_tankeh_syllabus_facts.txt`) and writes the graph above with `MERGE` statements.

## Querying

`graph/queries.py` has one function per common question:

| Question | Function |
| --- | --- |
| Who teaches COSC 369? | `find_professors_for_course` |
| What classes does Tankeh teach? | `find_courses_for_professor` |
| When are office hours? | `find_office_hours` |
| When does a course meet? | `find_course_schedule` |
| What assignments/deadlines does a course have? | `find_assignments` |
| What is a course's grading/attendance/... policy? | `find_policy` |
| What are a course's prerequisites (direct or indirect)? | `find_prerequisites` |

`find_prerequisites(conn, code, indirect=True)` uses a variable-length Cypher path (`-[:PREREQUISITE*1..]->`) to follow a prerequisite chain of any depth -- Neo4j's own equivalent of the recursive Prolog/Datalog rules described elsewhere in this document.

To try a query directly in Neo4j Browser (`http://localhost:7474` for a local server):

```cypher
MATCH (p:Professor)-[:TEACHES]->(c:Course) RETURN p, c LIMIT 50
```

---

# Datalog / Soufflé Reasoning

`reasoning/datalog/` demonstrates the same kind of deductive reasoning used in `prolog/rules.pl`, written in Soufflé Datalog instead.

```text
reasoning/datalog/
    generate_facts.py    regenerates professors.dl and courses.dl from real project data
    professors.dl        generated: professor/1 and department/2 facts
    courses.dl           generated facts + a recursive rule over prerequisite/2
    relationships.dl     hand-written: #includes the two files above, adds derived relationships
```

`professors.dl` and `courses.dl` are regenerated directly from `output/class_schedule.csv` and `data/faculty_info.txt`, the same way `prolog/generated_facts.pl` is regenerated from the C scheduler's output -- so none of the three reasoning backends (Prolog, Neo4j, Datalog) can drift out of sync with the real data.

`courses.dl` includes the recursive rule:

```prolog
.decl indirect_prerequisite(course: symbol, prereq: symbol)

indirect_prerequisite(C, P) :- prerequisite(C, P).

indirect_prerequisite(C, P) :-
    prerequisite(C, M),
    indirect_prerequisite(M, P).
```

`relationships.dl` adds two more derived relationships on top (two professors who teach the same course, and two professors in the same department), plus one that combines a base fact with the recursive rule above (which prerequisites a professor's own courses indirectly require).

## Running it

```bash
make datalog
```

This regenerates the fact files and runs all three Souffle programs, writing one CSV per output relation to `reasoning/datalog/output/`.

Example output:

```text
$ cat reasoning/datalog/output/indirect_prerequisite.csv
COSC 214	COSC 101
COSC 330	COSC 101
COSC 369	COSC 101
COSC 369	COSC 214
COSC 369	COSC 330

$ cat reasoning/datalog/output/professor_prerequisite_chain.csv
Dr. Appolo Tankeh	COSC 369	COSC 101
Dr. Appolo Tankeh	COSC 369	COSC 214
Dr. Appolo Tankeh	COSC 369	COSC 330
```

`COSC 369 -> COSC 101` is derived through two hops (`COSC 369 -> COSC 214/COSC 330 -> COSC 101`), the same transitive-closure result produced independently by the Prolog rule above and by Neo4j's variable-length path.

---

# Backend Query Service

`backend/query_service.py` is the single Python interface in front of both knowledge backends. Calling code never needs to know whether Prolog or Neo4j answered a question, or whether a connection failed -- every function returns the same dictionary shape:

```python
# Found:
{
    "found": True,
    "answer": "Professor Tankeh teaches COSC 369.",
    "source": "neo4j",   # or "prolog"
    "reasoning": None,
}

# Not found:
{
    "found": False,
    "answer": None,
    "source": "prolog",
    "reasoning": "No matching information found.",
}
```

It tries Neo4j first (if `NEO4J_PASSWORD` is set and the server answers) and transparently falls back to Prolog otherwise, so it works out of the box with no Neo4j server at all.

`ask_questions.py` (used by both the terminal chat and the Streamlit `chat_app.py`) calls directly into this module -- `nlp_tools.py` identifies the professor, course, and intent behind a question, and `ask_questions.py` passes that straight to the matching function here instead of querying Prolog itself. One function per supported chatbot intent:

| Question | Function |
| --- | --- |
| Who teaches a course? | `get_professors_for_course` |
| What courses does a professor teach? | `get_courses_for_professor` |
| When are a professor's office hours? | `get_office_hours` |
| Which office hours are on a given day? | `get_office_hours_on_day` |
| Where is a professor's office? | `get_professor_office` |
| What department is a professor in? | `get_professor_department` |
| What is a professor's email? | `get_professor_email` |
| What are a course's prerequisites? | `get_prerequisites` |
| What is a course's description? | `get_description` |
| What is a course's grading policy? | `get_grading_policy` |
| What is a course's attendance/late-work/device/academic-integrity policy? | `get_policy` |
| When is a course event (midterm, final, etc.)? | `get_event` |
| When does a course meet? | `get_course_meetings` |

A second, more general set of functions (`search_professor`, `get_course_info`, `get_assignments`, and `run_reasoning_query`, which runs the recursive prerequisite derivation described above and reports how the answer was derived in the `reasoning` field) is exercised by the module's own self-test rather than by the chatbot directly.

Run the self-test:

```bash
make backend-test
```

---

# Testing Prolog Directly

Start SWI-Prolog:

```bash
swipl
```

Load the generated facts:

```prolog
consult('prolog/generated_facts.pl').
```

Load the rules:

```prolog
consult('prolog/rules.pl').
```

Example:

```prolog
teaches_course(Professor, 'COSC 369').
```

Possible result:

```text
Professor = 'Dr. Appolo Tankeh'.
```

Example prerequisite query:

```prolog
course_prerequisite('COSC 369', Prerequisite).
```

Press:

```text
;
```

to request another result.

Regenerate and run the Datalog examples:

```bash
make datalog
```

Load the same data into Neo4j (requires `NEO4J_PASSWORD` and a reachable server):

```bash
make graph-load
```

Run the backend query service self-test:

```bash
make backend-test
```

Clean generated build/output files:

```bash
make clean
```

On Windows, use the Python launcher when necessary:

```bash
make run PYTHON=py
```

```bash
make knowledge PYTHON=py
```

```bash
make demo PYTHON=py
```

```bash
make ask PYTHON=py
```

Commands underneath Makefile targets must begin with a tab character, not spaces.

Most editors convert tabs to spaces automatically, which breaks the Makefile.

If Make reports an error such as:

```text
*** missing separator.  Stop.
```

the usual cause is a target's command line being indented with spaces instead of a tab.
