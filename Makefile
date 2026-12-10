# ============================================================================
# Makefile - COSC 369 Project 1: Faculty Teaching & Office-Hours Scheduler
#
# Builds src/course.c, src/faculty.c, src/parser.c and src/scheduler.c into a
# static library (lib/libschedule.a), then compiles src/main.c and links it
# against that library to produce bin/scheduler.
#
# make run:
#   Runs the C scheduler and creates the CSV, text, and Excel outputs.
#
# make knowledge:
#   Runs the scheduler and generates the Prolog knowledge base.
#
# make ask:
#   Generates the knowledge base and starts the interactive question system.
#
# make demo:
#   Generates the knowledge base and runs automatic demonstration questions.
#
# make datalog:
#   Regenerates reasoning/datalog/professors.dl and courses.dl from the
#   project's real data, then runs all three Souffle Datalog programs.
#
# make graph-load:
#   Loads the same data into Neo4j (requires NEO4J_PASSWORD to be set and a
#   reachable Neo4j server -- see README.md).
#
# make backend-test:
#   Runs backend/query_service.py's self-test, exercising every function
#   Person 1's chatbot calls.
# ============================================================================

CC := cc
CFLAGS := -Wall -Wextra -std=c11 -Iinclude -g
AR := ar
ARFLAGS := rcs
PYTHON ?= python

SRC_DIR := src
BUILD_DIR := build
LIB_DIR := lib
BIN_DIR := bin
DATA_DIR := data
OUT_DIR := output
SCRIPT_DIR := scripts
PROLOG_DIR := prolog

LIB_SOURCES := $(SRC_DIR)/course.c $(SRC_DIR)/faculty.c $(SRC_DIR)/parser.c $(SRC_DIR)/scheduler.c
LIB_OBJECTS := $(patsubst $(SRC_DIR)/%.c,$(BUILD_DIR)/%.o,$(LIB_SOURCES))

MAIN_SOURCE := $(SRC_DIR)/main.c
MAIN_OBJECT := $(BUILD_DIR)/main.o

STATIC_LIB := $(LIB_DIR)/libschedule.a
TARGET := $(BIN_DIR)/scheduler

CLASS_FILE := $(DATA_DIR)/class_schedule.txt
FACULTY_FILE := $(DATA_DIR)/faculty_info.txt

SYLLABUS_FACTS := $(DATA_DIR)/syllabi/appolo_tankeh_syllabus_facts.txt
GENERATED_FACTS := $(PROLOG_DIR)/generated_facts.pl
RULES_FILE := $(PROLOG_DIR)/rules.pl

REASONING_DIR := reasoning
DATALOG_DIR := $(REASONING_DIR)/datalog
DATALOG_OUT := $(DATALOG_DIR)/output
SOUFFLE := souffle

.PHONY: all run docs knowledge ask demo datalog graph-load backend-test clean


# --- build everything --------------------------------------------------------

all: $(TARGET)


# --- static library ----------------------------------------------------------

$(STATIC_LIB): $(LIB_OBJECTS) | $(LIB_DIR)
	$(AR) $(ARFLAGS) $@ $(LIB_OBJECTS)


# --- final executable, linked against the static library --------------------

$(TARGET): $(MAIN_OBJECT) $(STATIC_LIB) | $(BIN_DIR)
	$(CC) $(CFLAGS) -o $@ $(MAIN_OBJECT) -L$(LIB_DIR) -lschedule


# --- object files ------------------------------------------------------------

$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@


# --- directories -------------------------------------------------------------

$(BUILD_DIR) $(LIB_DIR) $(BIN_DIR) $(OUT_DIR):
	mkdir -p $@


# --- run original scheduler and create Excel output --------------------------

run: $(TARGET) | $(OUT_DIR)
	./$(TARGET) $(CLASS_FILE) $(FACULTY_FILE) $(OUT_DIR)
	$(PYTHON) $(SCRIPT_DIR)/csv_to_excel.py \
		$(OUT_DIR)/class_schedule.csv \
		$(OUT_DIR)/office_hours.csv \
		$(OUT_DIR)/faculty_schedule.xlsx


# --- create Prolog knowledge base -------------------------------------------

knowledge: run
	$(PYTHON) $(SCRIPT_DIR)/build_knowledge_base.py \
		$(OUT_DIR)/class_schedule.csv \
		$(OUT_DIR)/office_hours.csv \
		$(FACULTY_FILE) \
		$(SYLLABUS_FACTS) \
		$(GENERATED_FACTS)


# --- interactive question system --------------------------------------------

ask: knowledge
	$(PYTHON) $(SCRIPT_DIR)/ask_questions.py


# --- automatic question demonstration ---------------------------------------

demo: knowledge
	$(PYTHON) $(SCRIPT_DIR)/ask_questions.py --demo


# --- alias: make docs is the same as make run -------------------------------

docs: run


# --- regenerate and run the Souffle Datalog examples -------------------------

datalog: knowledge
	$(PYTHON) $(DATALOG_DIR)/generate_facts.py
	mkdir -p $(DATALOG_OUT)
	$(SOUFFLE) -F $(DATALOG_DIR) -D $(DATALOG_OUT) $(DATALOG_DIR)/professors.dl
	$(SOUFFLE) -F $(DATALOG_DIR) -D $(DATALOG_OUT) $(DATALOG_DIR)/courses.dl
	$(SOUFFLE) -F $(DATALOG_DIR) -D $(DATALOG_OUT) $(DATALOG_DIR)/relationships.dl
	@echo "Datalog results written to $(DATALOG_OUT)/*.csv"


# --- load the same data into Neo4j -------------------------------------------
# Requires NEO4J_PASSWORD to be set and a reachable Neo4j server.

graph-load: run
	$(PYTHON) -m graph.neo4j_loader \
		$(OUT_DIR)/class_schedule.csv \
		$(OUT_DIR)/office_hours.csv \
		$(FACULTY_FILE) \
		$(SYLLABUS_FACTS)


# --- exercise every backend/query_service.py function ------------------------

backend-test: knowledge
	$(PYTHON) -m backend.query_service


# --- remove generated build/output files ------------------------------------

clean:
	rm -rf $(BUILD_DIR) $(LIB_DIR) $(BIN_DIR) $(OUT_DIR) $(DATALOG_OUT)
	rm -f $(GENERATED_FACTS) $(DATALOG_DIR)/professors.dl $(DATALOG_DIR)/courses.dl