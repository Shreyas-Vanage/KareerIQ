import re
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier

TRACK_DEFINITIONS = {
    "Python Developer": {
        "core_skills": [
            "python", "sql", "flask", "django", "rest api", "git", "pytest", "docker"
        ],
        "action_steps": {
            "python": "Practice modular Python design, data structures, and exception handling.",
            "sql": "Write relational queries covering joins, aggregations, and table indexing.",
            "flask": "Build structured Flask blueprints with clean request/response validation.",
            "django": "Practice Django ORM models, views, forms, and authentication flows.",
            "rest api": "Design RESTful endpoints with proper status codes and JSON schemas.",
            "git": "Use feature branches, meaningful commits, and pull-request workflows.",
            "pytest": "Add automated unit tests for business logic and API routes.",
            "docker": "Containerize a backend web app using a lightweight Dockerfile."
        },
        "question_bank": [
            "How do Python lists, dictionaries, and sets differ in lookup and insertion performance?",
            "How do you design a REST API endpoint so invalid client input fails cleanly?",
            "When does adding a database index speed up reads, and when can it slow down writes?",
            "Walk through how you debug a failing route or slow query in a Python web app."
        ]
    },
    "Full Stack Developer": {
        "core_skills": [
            "python", "sql", "html", "css", "javascript", "rest api", "git", "flask"
        ],
        "action_steps": {
            "python": "Strengthen backend request handling, business rules, and API integration.",
            "sql": "Design normalized relational schemas and parameterized SQL queries.",
            "html": "Structure semantic, accessible forms and multi-view templates.",
            "css": "Build responsive layouts using Flexbox, Grid, and clean spacing.",
            "javascript": "Practice DOM events, client-side validation, and async fetch calls.",
            "rest api": "Connect frontend UI components cleanly to backend JSON endpoints.",
            "git": "Maintain clean version history and isolated feature branches in Git.",
            "flask": "Render server templates and serve JSON routes cleanly in Flask."
        },
        "question_bank": [
            "Trace how data moves from an HTML form submit to SQLite/SQL and back to the UI.",
            "Explain the difference between synchronous code and async fetch calls in JavaScript.",
            "Why do you validate user input on both the browser side and the server side?",
            "How do you organize templates and routes as a web app grows beyond two pages?"
        ]
    },
    "Data / ML Engineer": {
        "core_skills": [
            "python", "sql", "scikit-learn", "pandas", "numpy", "machine learning", "git"
        ],
        "action_steps": {
            "python": "Write reproducible Python scripts for data ingestion and evaluation.",
            "sql": "Extract, filter, and aggregate structured datasets directly in SQL.",
            "scikit-learn": "Build preprocessing + estimator pipelines with proper train/test splits.",
            "pandas": "Practice cleaning missing values, merging tables, and feature grouping.",
            "numpy": "Use vectorized array operations and shape/dtype checks in numerical code.",
            "machine learning": "Focus on overfitting control, cross-validation, and metric selection.",
            "git": "Version preprocessing scripts, experiment configs, and model code in Git."
        },
        "question_bank": [
            "How do you prevent data leakage when scaling or encoding features before training?",
            "When would you rely on precision, recall, or F1 score instead of raw accuracy?",
            "Describe your step-by-step workflow for cleaning and validating a messy dataset.",
            "How would you expose a trained Scikit-Learn model inside a web application?"
        ]
    }
}

RECOGNIZED_VOCAB = sorted({
    skill
    for spec in TRACK_DEFINITIONS.values()
    for skill in spec["core_skills"]
} | {
    "java", "c++", "react", "node", "nlp", "data preprocessing", "jupyter", "linux"
})


def _build_track_model():
    # Features: [cgpa, backend_hits, frontend_hits, ml_hits, total_detected]
    samples_x = np.array([
        [8.5, 3, 1, 1, 7],
        [7.9, 3, 0, 0, 5],
        [8.3, 2, 1, 1, 6],
        [7.6, 2, 1, 0, 5],
        [8.1, 2, 3, 0, 7],
        [7.7, 1, 3, 0, 6],
        [8.4, 2, 3, 1, 7],
        [7.8, 1, 2, 0, 5],
        [8.7, 2, 0, 3, 7],
        [8.2, 2, 0, 3, 6],
        [7.7, 1, 0, 2, 5],
        [8.9, 3, 0, 3, 8],
    ], dtype=float)

    labels_y = np.array([
        "Python Developer",
        "Python Developer",
        "Python Developer",
        "Python Developer",
        "Full Stack Developer",
        "Full Stack Developer",
        "Full Stack Developer",
        "Full Stack Developer",
        "Data / ML Engineer",
        "Data / ML Engineer",
        "Data / ML Engineer",
        "Data / ML Engineer",
    ])

    estimator = GradientBoostingClassifier(random_state=17)
    estimator.fit(samples_x, labels_y)
    return estimator


_TRACK_MODEL = _build_track_model()


def scan_skills_from_text(raw_text: str) -> list[str]:
    normalized = " " + re.sub(r"[^a-z0-9+#./-]+", " ", raw_text.lower()) + " "
    detected = []
    for term in RECOGNIZED_VOCAB:
        pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
        if re.search(pattern, normalized):
            detected.append(term)
    return detected


def evaluate_profile(resume_body: str, desired_role: str, academic_cgpa: float) -> dict:
    if desired_role not in TRACK_DEFINITIONS:
        desired_role = "Python Developer"

    detected_terms = scan_skills_from_text(resume_body)
    spec = TRACK_DEFINITIONS[desired_role]
    required = spec["core_skills"]

    matched = [s for s in required if s in detected_terms]
    gaps = [s for s in required if s not in detected_terms]

    backend_hits = sum(1 for s in ["python", "flask", "django", "rest api"] if s in detected_terms)
    frontend_hits = sum(1 for s in ["html", "css", "javascript", "react"] if s in detected_terms)
    ml_hits = sum(1 for s in ["scikit-learn", "pandas", "numpy", "machine learning", "nlp"] if s in detected_terms)

    vector = np.array([[
        float(academic_cgpa),
        float(backend_hits),
        float(frontend_hits),
        float(ml_hits),
        float(len(detected_terms)),
    ]])
    recommended_track = str(_TRACK_MODEL.predict(vector)[0])

    coverage_ratio = len(matched) / max(len(required), 1)
    cgpa_component = min(max(float(academic_cgpa) / 10.0, 0.5), 1.0)
    readiness_pct = round((coverage_ratio * 80.0) + (cgpa_component * 20.0), 1)

    roadmap_steps = [
        spec["action_steps"][skill]
        for skill in gaps
        if skill in spec["action_steps"]
    ]
    if not roadmap_steps:
        roadmap_steps = [
            f"Build and document an end-to-end {desired_role} project demonstrating clean architecture.",
            "Practice timed problem-solving and system walkthrough explanations."
        ]

    interview_prompts = list(spec["question_bank"][:3])
    for missing_skill in gaps[:2]:
        interview_prompts.append(
            f"For a {desired_role} role, how would you apply {missing_skill} in a production workflow?"
        )

    return {
        "desired_role": desired_role,
        "recommended_track": recommended_track,
        "readiness_pct": readiness_pct,
        "matched_skills": matched,
        "missing_skills": gaps,
        "roadmap_steps": roadmap_steps[:4],
        "interview_prompts": interview_prompts[:5],
    }