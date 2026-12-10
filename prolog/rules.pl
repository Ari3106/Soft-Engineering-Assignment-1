% ============================================================
% rules.pl
% Faculty Schedule Knowledge System
% ============================================================

teaches_course(Professor, Course) :-
    teaches(Professor, Course).

professor_course(Professor, Course) :-
    teaches(Professor, Course).

professor_office_hours(
    Professor,
    Day,
    Start,
    End,
    RelatedCourse
) :-
    office_hour(
        Professor,
        Day,
        Start,
        End,
        RelatedCourse
    ).

office_hours_on_day(
    Day,
    Professor,
    Start,
    End,
    RelatedCourse
) :-
    office_hour(
        Professor,
        Day,
        Start,
        End,
        RelatedCourse
    ).

course_meeting(
    Course,
    Day,
    Start,
    End
) :-
    class_meets(
        Course,
        Day,
        Start,
        End
    ).

professor_available_on(
    Professor,
    Day
) :-
    office_hour(
        Professor,
        Day,
        _,
        _,
        _
    ).

has_syllabus_information(Course) :-
    syllabus_course(
        Course,
        _
    ).

course_prerequisite(
    Course,
    Prerequisite
) :-
    prerequisite(
        Course,
        Prerequisite
    ).

% ============================================================
% Added for the Neo4j / Prolog / Datalog backend extension.
%
% The rules below derive information that is NOT stored as a
% single fact anywhere in generated_facts.pl -- each one is
% computed by joining two or more existing facts together.
% ============================================================

% ------------------------------------------------------------
% indirect_prerequisite/2
%
% Recursive, transitive closure over prerequisite/2.
%
% prerequisite/2 only stores direct prerequisites, e.g.:
%
%   prerequisite('COSC 369', 'COSC 214').
%   prerequisite('COSC 214', 'COSC 101').
%
% indirect_prerequisite/2 derives the full chain, so
% indirect_prerequisite('COSC 369', 'COSC 101') succeeds even
% though no single fact says so directly. This is the same
% transitive-closure idea demonstrated in Soufflé Datalog at
% reasoning/datalog/courses.dl, and with a variable-length
% Cypher path ( -[:PREREQUISITE*1..]-> ) in graph/queries.py.
% ------------------------------------------------------------

indirect_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Prerequisite).

indirect_prerequisite(Course, Prerequisite) :-
    prerequisite(Course, Middle),
    indirect_prerequisite(Middle, Prerequisite).

% ------------------------------------------------------------
% colleague/2
%
% Two faculty members in the same department. Derived by
% joining department/2 with itself -- there is no single
% "colleague" fact stored anywhere.
% ------------------------------------------------------------

colleague(ProfessorA, ProfessorB) :-
    department(ProfessorA, Department),
    department(ProfessorB, Department),
    ProfessorA \= ProfessorB.

% ------------------------------------------------------------
% shares_course/3
%
% Two professors who teach the same course (e.g. two sections
% of the same cross-listed course). Derived by joining
% teaches/2 with itself on the shared course.
% ------------------------------------------------------------

shares_course(ProfessorA, ProfessorB, Course) :-
    teaches(ProfessorA, Course),
    teaches(ProfessorB, Course),
    ProfessorA \= ProfessorB.

% ------------------------------------------------------------
% professor_available_at/3
%
% Determines whether a professor has office hours scheduled on
% a given day that are related to a specific course, i.e. "is
% this professor available for COSC 369 questions on Tuesday?"
% Derived by joining office_hour/5 on both Day and RelatedCourse
% at once, which is more specific than professor_available_on/2
% above (which only checks the day).
% ------------------------------------------------------------

professor_available_at(Professor, Day, Course) :-
    office_hour(Professor, Day, _, _, Course).