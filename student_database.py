import csv
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


DB_PATH = Path(__file__).with_name("student_performance.db")
CSV_PATH = DB_PATH.with_name("StudentPerformanceFactors.csv")
FIELDS = {
    "Gender": "TEXT NOT NULL",
    "Age": "INTEGER",
    "Hours_Studied": "INTEGER NOT NULL",
    "Attendance": "INTEGER NOT NULL",
    "Exam_Score": "INTEGER NOT NULL",
    "Parental_Involvement": "TEXT",
    "Access_to_Resources": "TEXT",
    "Motivation_Level": "TEXT",
    "Extracurricular_Activities": "TEXT",
    "Sleep_Hours": "INTEGER",
    "Previous_Scores": "INTEGER",
    "Internet_Access": "TEXT",
    "Tutoring_Sessions": "INTEGER",
    "Family_Income": "TEXT",
    "Teacher_Quality": "TEXT",
    "School_Type": "TEXT",
    "Peer_Influence": "TEXT",
    "Physical_Activity": "INTEGER",
    "Learning_Disabilities": "TEXT",
    "Parental_Education_Level": "TEXT",
    "Distance_from_Home": "TEXT",
}
FIELD_NAMES = ", ".join(FIELDS)
INSERT = f"INSERT INTO student ({FIELD_NAMES}) VALUES ({', '.join('?' for _ in FIELDS)})"
UPDATE = f"UPDATE student SET {', '.join(f'{field} = ?' for field in FIELDS)} WHERE Student_ID = ?"


def initialize_database():
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0] >= 1:
            return
        definitions = ", ".join(f"{name} {kind}" for name, kind in FIELDS.items())
        db.execute(f"CREATE TABLE student (Student_ID INTEGER PRIMARY KEY AUTOINCREMENT, {definitions})")
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as source:
            db.executemany(
                INSERT,
                (tuple(row.get(field) or None for field in FIELDS) for row in csv.DictReader(source)),
            )
        db.execute("PRAGMA user_version = 1")


def read_students():
    with closing(sqlite3.connect(DB_PATH)) as db:
        return pd.read_sql_query("SELECT * FROM student ORDER BY Student_ID", db)


def find_student(student_id):
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM student WHERE Student_ID = ?", (student_id,)).fetchone()


def add_student(values):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        return db.execute(INSERT, tuple(values[field] for field in FIELDS)).lastrowid


def update_student(student_id, values):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        return db.execute(UPDATE, (*[values[field] for field in FIELDS], student_id)).rowcount


def delete_student(student_id):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        return db.execute("DELETE FROM student WHERE Student_ID = ?", (student_id,)).rowcount
