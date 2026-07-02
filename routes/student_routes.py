"""
routes/student_routes.py
--------------------------
All routes a logged-in STUDENT can access: dashboard, jobs, apply,
profile, resume upload, and AI resume analysis.
"""

import os
import time
from flask import (
    Blueprint, render_template, request, redirect,
    url_for, session, flash, current_app, send_from_directory, abort
)

from werkzeug.utils import secure_filename

from utils.decorators import login_required
from utils.validators import is_valid_phone, is_valid_cgpa

from utils.resume_analyzer import extract_text_from_pdf, analyze_resume_against_job

from models.student import (
    get_student_by_id,
    update_student_profile,
    update_resume_filename
)

from models.job import get_all_open_jobs, get_job_by_id
from models.application import (
    get_applications_by_student,
    has_already_applied,
    create_application
)
from models.resume_analysis import (
    save_analysis,
    get_analyses_for_student
)

student_bp = Blueprint("student", __name__, url_prefix="/student")


# ---------------- DASHBOARD ----------------
@student_bp.route("/dashboard")
@login_required("student")
def dashboard():
    student = get_student_by_id(session["user_id"])
    applications = get_applications_by_student(session["user_id"])

    summary = {
        "total_applications": len(applications),
        "pending": sum(1 for a in applications if a["status"] == "Pending"),
        "shortlisted": sum(1 for a in applications if a["status"] == "Shortlisted"),
        "selected": sum(1 for a in applications if a["status"] == "Selected"),
    }

    return render_template(
        "student/dashboard.html",
        student=student,
        summary=summary,
        recent=applications[:5]
    )


# ---------------- JOB LIST (FIXED MISSING ROUTE) ----------------
@student_bp.route("/jobs")
@login_required("student")
def jobs():
    keyword = request.args.get("q", "").strip()
    job_list = get_all_open_jobs(search_keyword=keyword if keyword else None)

    applied_ids = {
        a["job_id"] for a in get_applications_by_student(session["user_id"])
    }

    student = get_student_by_id(session["user_id"])
    has_resume = bool(student and student.get("resume_filename"))

    return render_template(
        "student/jobs.html",
        jobs=job_list,
        keyword=keyword,
        applied_ids=applied_ids,
        has_resume=has_resume,
    )


# ---------------- APPLY JOB ----------------
@student_bp.route("/jobs/<int:job_id>/apply", methods=["POST"])
@login_required("student")
def apply(job_id):
    job = get_job_by_id(job_id)

    if not job or job["status"] != "Open":
        flash("This job is not available.", "error")
        return redirect(url_for("student.jobs"))

    if has_already_applied(session["user_id"], job_id):
        flash("Already applied.", "error")
        return redirect(url_for("student.jobs"))

    create_application(session["user_id"], job_id)

    flash("Application submitted!", "success")
    return redirect(url_for("student.jobs"))


# ---------------- APPLICATIONS ----------------
@student_bp.route("/applications")
@login_required("student")
def applications():
    data = get_applications_by_student(session["user_id"])
    return render_template("student/applications.html", applications=data)


# ---------------- PROFILE ----------------
@student_bp.route("/profile", methods=["GET", "POST"])
@login_required("student")
def profile():

    if request.method == "GET":
        student = get_student_by_id(session["user_id"])
        return render_template("student/edit_profile.html", student=student)

    form = request.form

    if not is_valid_phone(form.get("phone", "")):
        flash("Invalid phone number.", "error")
        return redirect(url_for("student.profile"))

    if not is_valid_cgpa(form.get("cgpa", 0)):
        flash("Invalid CGPA.", "error")
        return redirect(url_for("student.profile"))

    update_student_profile(
        student_id=session["user_id"],
        full_name=form.get("full_name", "").strip(),
        phone=form.get("phone", "").strip(),
        branch=form.get("branch", "").strip(),
        cgpa=form.get("cgpa"),
        graduation_year=form.get("graduation_year") or None,
        resume_link=form.get("resume_link", "").strip(),
    )

    flash("Profile updated.", "success")
    return redirect(url_for("student.profile"))


# ---------------- RESUME UPLOAD ----------------
@student_bp.route("/resume/upload", methods=["POST"])
@login_required("student")
def upload_resume():

    file = request.files.get("resume")

    if not file or file.filename == "":
        flash("Upload a PDF.", "error")
        return redirect(url_for("student.dashboard"))

    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF allowed.", "error")
        return redirect(url_for("student.dashboard"))

    safe_name = secure_filename(file.filename)

    new_filename = f"student_{session['user_id']}_{int(time.time())}_{safe_name}"

    save_path = os.path.join(
        current_app.config["RESUME_UPLOAD_FOLDER"],
        new_filename
    )

    file.save(save_path)

    update_resume_filename(session["user_id"], new_filename)

    flash("Resume uploaded successfully.", "success")
    return redirect(url_for("student.dashboard"))


# ---------------- VIEW RESUME ----------------
@student_bp.route("/resume/view")
@login_required("student")
def view_resume():

    student = get_student_by_id(session["user_id"])

    if not student or not student.get("resume_filename"):
        flash("No resume uploaded.", "error")
        return redirect(url_for("student.dashboard"))

    return send_from_directory(
        current_app.config["RESUME_UPLOAD_FOLDER"],
        student["resume_filename"]
    )


# ---------------- RESUME ANALYSES ----------------
@student_bp.route("/resume/analyses")
@login_required("student")
def resume_analyses():

    data = get_analyses_for_student(session["user_id"])

    return render_template(
        "student/resume_analyses.html",
        analyses=data
    )


# ---------------- JOB ANALYSIS ----------------
@student_bp.route("/jobs/<int:job_id>/analyze")
@login_required("student")
def analyze_resume(job_id):

    job = get_job_by_id(job_id)
    if not job:
        abort(404)

    student = get_student_by_id(session["user_id"])

    if not student or not student.get("resume_filename"):
        flash("Upload resume first.", "error")
        return redirect(url_for("student.dashboard"))

    resume_path = os.path.join(
        current_app.config["RESUME_UPLOAD_FOLDER"],
        student["resume_filename"]
    )

    if not os.path.exists(resume_path):
        flash("Resume file missing.", "error")
        return redirect(url_for("student.dashboard"))

    resume_text = extract_text_from_pdf(resume_path)
    job_text = f"{job['title']} {job['description']}"

    result = analyze_resume_against_job(resume_text, job_text)

    if not isinstance(result, dict):
        result = {}

    result.setdefault("match_score", 0)
    result.setdefault("missing_skills", [])
    result.setdefault("suggestions", [])

    save_analysis(session["user_id"], job_id, result)

    return render_template(
        "student/resume_analyzer.html",
        job=job,
        result=result
    )