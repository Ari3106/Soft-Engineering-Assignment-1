
# Faculty Scheduling, Prolog Knowledge System, and Syllabus GPT

COSC 369 – Software Engineering I

## Overview

This project began as a faculty teaching and office-hours scheduling system written in C.

The original program reads class-schedule information and faculty information, generates teaching schedules and conflict-free office-hour schedules, and creates CSV, text, and Excel output files.

The project was later extended with Python, SWI-Prolog, and PySwip to create a searchable knowledge base containing faculty, course, office-hour, and syllabus information.

For the final project, the system has been extended again into a GPT-style syllabus assistant.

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

The existing Prolog knowledge base remains responsible for storing and reasoning over the available syllabus and faculty information.

---

# Main Project Features

The project currently contains three connected parts.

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
- Uses Prolog rules for querying and deductive reasoning
- Allows questions to be asked through Python using PySwip

## 3. Syllabus GPT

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

The current system works as follows:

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
                     v
          build_knowledge_base.py
                     |
                     v
          generated_facts.pl
                     +
                 rules.pl
                     |
                     v
                SWI-Prolog
                     |
                     v
                  PySwip
                     |
                     v
             NLP Processing
        ------------------------
        RapidFuzz
        Entity Recognition
        Intent Recognition
        Scope Checking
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
```

Install them with:

```bash
python -m pip install -r requirements.txt
```

On Windows, the Python launcher can also be used:

```bash
py -m pip install -r requirements.txt
```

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

Instead, syllabus information is added later by the Python and Prolog knowledge-system extension.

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

`generated_facts.pl` is generated automatically and should not normally be edited manually.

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
- Prerequisites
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

The rules determine how the information can be queried.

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

An example rule is:

```prolog
teaches_course(Professor, Course) :-
    teaches(Professor, Course).
```

Another example is:

```prolog
course_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Prerequisite).
```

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

# Person 1 - NLP and User Interface

Person 1 is responsible for the user-facing portion of the final project.

This includes:

- Maintaining the existing document/knowledge-base connection
- RapidFuzz typo matching
- Professor recognition
- Course recognition
- Intent recognition
- Scope checking
- Unsupported-information handling
- Terminal interaction
- Streamlit GPT-style interface

The Person 1 flow is:

```text
User Question
      |
      v
Typo / Fuzzy Matching
      |
      v
Entity Recognition
      |
      v
Intent Recognition
      |
      v
Scope Check
      |
      v
Prolog Knowledge Base
      |
      v
Natural-Language Answer
```

---

# Person 2 - Neo4j and Reasoning Extension

The second portion of the final project is designed to extend the backend.

Planned Person 2 work includes:

- Neo4j graph database
- Graph modeling
- Cypher queries
- Python-to-Neo4j integration
- Graph-based faculty/course relationships
- Prolog and Datalog reasoning integration
- Soufflé Datalog examples
- Machine-learning data/model-management relationships

The planned full architecture is:

```text
                    USER
                     |
                     v
               Syllabus GPT
                     |
                     v
              NLP Processing
                     |
                     v
                Query Router
               /            \
              v              v
           Prolog           Neo4j
          Reasoning     Knowledge Graph
               \            /
                \          /
                  v      v
                   Answer
```

Neo4j integration is a backend extension and does not require replacing the existing Streamlit frontend.

---

# Future Neo4j Graph Model

Example nodes may include:

```text
Professor
Course
Department
Syllabus
OfficeHour
Assignment
Policy
Dataset
Model
ModelVersion
```

Example relationships may include:

```text
Professor -[:TEACHES]-> Course
```

```text
Professor -[:HAS_OFFICE_HOUR]-> OfficeHour
```

```text
Course -[:HAS_SYLLABUS]-> Syllabus
```

```text
Course -[:HAS_POLICY]-> Policy
```

```text
Course -[:PREREQUISITE]-> Course
```

For machine-learning data and model management:

```text
Dataset -[:USED_TO_TRAIN]-> Model
```

```text
Model -[:HAS_VERSION]-> ModelVersion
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

Exit with:

```prolog
halt.
```

---

# Makefile Commands

Build the project:

```bash
make
```

Run the scheduler:

```bash
make run
```

Generate the Prolog knowledge base:

```bash
make knowledge
```

Run the automatic knowledge demo:

```bash
make demo
```

Run the interactive question system:

```bash
make ask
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

---

# Important Makefile Rule

Commands underneath Makefile targets must begin with a
