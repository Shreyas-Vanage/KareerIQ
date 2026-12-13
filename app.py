import io
from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, url_for
from pypdf import PdfReader

from career_engine import TRACK_DEFINITIONS, evaluate_profile
from storage import (
    ensure_schema,
    fetch_all_reports,
    fetch_recent_reports,
    fetch_report_by_id,
    save_report,
)

web_app = Flask(__name__)
web_app.secret_key = "kareeriq-local-session-secret"

ensure_schema()


def extract_document_text(uploaded_file) -> str:
    if not uploaded_file or not uploaded_file.filename:
        return ""

    lower_name = uploaded_file.filename.lower()
    content_bytes = uploaded_file.read()

    if lower_name.endswith(".pdf"):
        pdf_doc = PdfReader(io.BytesIO(content_bytes))
        return "\n".join((page.extract_text() or "") for page in pdf_doc.pages)

    return content_bytes.decode("utf-8", errors="ignore")


@web_app.route("/", methods=["GET"])
def home_page():
    recent_list = fetch_recent_reports(limit=5)
    return render_template(
        "index.html",
        available_tracks=list(TRACK_DEFINITIONS.keys()),
        recent_reports=recent_list,
    )


@web_app.route("/evaluate", methods=["POST"])
def run_evaluation():
    applicant_name = (request.form.get("applicant_name") or "Candidate").strip()
    desired_role = (request.form.get("desired_role") or "Python Developer").strip()
    manual_notes = (request.form.get("resume_text") or "").strip()

    try:
        academic_cgpa = float(request.form.get("academic_cgpa") or 8.0)
        academic_cgpa = max(0.0, min(10.0, academic_cgpa))
    except ValueError:
        academic_cgpa = 8.0

    file_text = extract_document_text(request.files.get("resume_file"))
    merged_text = "\n".join(chunk for chunk in (file_text, manual_notes) if chunk).strip()

    if not merged_text:
        flash("Please upload a .pdf/.txt resume or enter resume text before running analysis.", "warning")
        return redirect(url_for("home_page"))

    outcome = evaluate_profile(merged_text, desired_role, academic_cgpa)
    outcome["applicant_name"] = applicant_name
    outcome["academic_cgpa"] = academic_cgpa
    outcome["recorded_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")

    created_id = save_report(outcome)
    return redirect(url_for("report_detail", report_id=created_id))


@web_app.route("/report/<int:report_id>", methods=["GET"])
def report_detail(report_id: int):
    report = fetch_report_by_id(report_id)
    if not report:
        flash("Requested report was not found.", "danger")
        return redirect(url_for("home_page"))

    return render_template("result.html", report=report)


@web_app.route("/records", methods=["GET"])
def records_archive():
    all_rows = fetch_all_reports()
    return render_template("history.html", all_reports=all_rows)


if __name__ == "__main__":
    web_app.run(debug=True, port=5000)