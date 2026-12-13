# KareerIQ — Smart Resume Analysis, Pathing & Interview Prep

## 1. Project Summary
**KareerIQ** addresses **Problem Statement 01: AI-Powered Education & Career Intelligence Platform**. It evaluates a candidate's resume or technical summary alongside academic CGPA to calculate a role-readiness score, highlight missing skills, predict a suitable career track using a Scikit-Learn classifier, generate a step-by-step learning roadmap, and produce targeted interview questions.

## 2. Core Capabilities
- **Resume & Skill Extraction:** Parses uploaded `.pdf` (via `pypdf`) and `.txt` files or pasted text to detect technical skills against track requirements.
- **Career Track Prediction & Readiness Scoring:** Uses a `GradientBoostingClassifier` from Scikit-Learn alongside skill coverage and CGPA weighting to compute a readiness percentage and suggest a career track (`Python Developer`, `Full Stack Developer`, or `Data / ML Engineer`).
- **Actionable Learning Roadmap & Interview Prep:** Maps missing core skills to concrete next steps and generates role-specific and gap-focused interview questions.
- **Persistent Evaluation History:** Stores and retrieves past candidate reports in a local SQLite database (`kareeriq.db`).

## 3. Architecture & File Overview
- `app.py`: Flask routes (`home_page`, `run_evaluation`, `report_detail`, `records_archive`), file text extraction, and request handling.
- `career_engine.py`: Skill scanner, Scikit-Learn career track estimator, readiness scorer, roadmap builder, and interview question generator.
- `storage.py`: SQLite schema initialization, seed records, and CRUD helpers for `candidate_reports`.
- `templates/`: Bootstrap 5 templates (`base.html`, `index.html`, `result.html`, `history.html`).
- `sample_resume.txt`: Ready-to-use sample resume for quick testing and live demonstration.

## 4. Setup & Execution
1. Create and activate the virtual environment:
   - Windows PowerShell: `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Run the application:
   - `python app.py`
4. Open `http://127.0.0.1:5000` in a browser.

## 5. Demo Walkthrough
1. Open the home screen and point out the recent evaluations panel backed by SQLite.
2. Enter a candidate profile (for example, 'Python Developer', CGPA `8.44`, and `sample_resume.txt`) and click **Evaluate Profile**.
3. Walk through the readiness score, matched vs. missing skills, learning roadmap, and interview questions on the report page, then open **Saved Records** to show persistence.