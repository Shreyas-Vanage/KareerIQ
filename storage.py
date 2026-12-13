import json
import sqlite3
from datetime import datetime
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent / "kareeriq.db"


def open_db():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def ensure_schema():
    connection = open_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidate_reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            applicant_name TEXT NOT NULL,
            desired_role TEXT NOT NULL,
            academic_cgpa REAL NOT NULL,
            recommended_track TEXT NOT NULL,
            readiness_pct REAL NOT NULL,
            matched_json TEXT NOT NULL,
            gaps_json TEXT NOT NULL,
            steps_json TEXT NOT NULL,
            prompts_json TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) AS total FROM candidate_reports")
    existing = cursor.fetchone()["total"]

    if existing == 0:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        starter_rows = [
            (
                "Shreyas Vanage",
                "Python Developer",
                8.44,
                "Python Developer",
                77.5,
                json.dumps(["python", "sql", "flask", "django", "rest api", "scikit-learn"]),
                json.dumps(["git", "docker", "pytest"]),
                json.dumps([
                    "Practice SQL joins, indexing, and query tuning on realistic relational tables.",
                    "Build clean REST APIs with input validation and clear HTTP status handling.",
                    "Write unit tests with pytest and package your service using Docker."
                ]),
                json.dumps([
                    "How do Python lists, dictionaries, and sets compare for lookup and insertion cost?",
                    "How do you structure REST API endpoints and handle invalid payloads cleanly?",
                    "How do indexes improve SQL query speed, and when can too many indexes hurt?"
                ]),
                timestamp,
            ),
            (
                "Rohan Kulkarni",
                "Data / ML Engineer",
                8.15,
                "Data / ML Engineer",
                68.0,
                json.dumps(["python", "sql", "scikit-learn", "pandas", "numpy"]),
                json.dumps(["machine learning", "nlp", "git"]),
                json.dumps([
                    "Strengthen data cleaning, missing-value handling, and feature engineering.",
                    "Practice train/validation splits, cross-validation, and avoiding data leakage.",
                    "Track experiments and code changes using Git branches and commits."
                ]),
                json.dumps([
                    "How do you prevent data leakage during preprocessing and model evaluation?",
                    "How do you choose between precision, recall, and F1 score for imbalanced data?",
                    "Walk through how you validate a dataset before training a model."
                ]),
                timestamp,
            ),
        ]

        cursor.executemany("""
            INSERT INTO candidate_reports (
                applicant_name, desired_role, academic_cgpa, recommended_track,
                readiness_pct, matched_json, gaps_json, steps_json, prompts_json, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, starter_rows)

    connection.commit()
    connection.close()


def save_report(payload: dict) -> int:
    connection = open_db()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO candidate_reports (
            applicant_name, desired_role, academic_cgpa, recommended_track,
            readiness_pct, matched_json, gaps_json, steps_json, prompts_json, recorded_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        payload["applicant_name"],
        payload["desired_role"],
        payload["academic_cgpa"],
        payload["recommended_track"],
        payload["readiness_pct"],
        json.dumps(payload["matched_skills"]),
        json.dumps(payload["missing_skills"]),
        json.dumps(payload["roadmap_steps"]),
        json.dumps(payload["interview_prompts"]),
        payload["recorded_at"],
    ))
    new_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return new_id


def fetch_report_by_id(report_id: int) -> dict | None:
    connection = open_db()
    row = connection.execute(
        "SELECT * FROM candidate_reports WHERE report_id = ?", (report_id,)
    ).fetchone()
    connection.close()

    if not row:
        return None

    return {
        "report_id": row["report_id"],
        "applicant_name": row["applicant_name"],
        "desired_role": row["desired_role"],
        "academic_cgpa": row["academic_cgpa"],
        "recommended_track": row["recommended_track"],
        "readiness_pct": row["readiness_pct"],
        "matched_skills": json.loads(row["matched_json"]),
        "missing_skills": json.dumps(json.loads(row["gaps_json"])) and json.loads(row["gaps_json"]),
        "roadmap_steps": json.loads(row["steps_json"]),
        "interview_prompts": json.loads(row["prompts_json"]),
        "recorded_at": row["recorded_at"],
    }


def fetch_recent_reports(limit: int = 5):
    connection = open_db()
    rows = connection.execute(
        """
        SELECT report_id, applicant_name, desired_role, recommended_track, readiness_pct, recorded_at
        FROM candidate_reports
        ORDER BY report_id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    connection.close()
    return rows


def fetch_all_reports():
    connection = open_db()
    rows = connection.execute(
        "SELECT * FROM candidate_reports ORDER BY report_id DESC"
    ).fetchall()
    connection.close()
    return rows