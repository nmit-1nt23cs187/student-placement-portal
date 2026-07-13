"""
routes/student_routes.py
--------------------------
All routes a logged-in STUDENT can access:
dashboard, jobs, apply, profile, resume upload,
and AI resume analysis (ATS system).
"""

import os
import time

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    current_app,
    send_from_directory,
    abort
)

from werkzeug.utils import secure_filename


from utils.decorators import login_required
from utils.validators import (
    is_valid_phone,
    is_valid_cgpa
)


# ---------------- ATS IMPORTS ----------------

from utils.resume_analyzer import (
    extract_text_from_pdf
)

from utils.ats_engine import (
    analyze_resume
)



# ---------------- MODELS ----------------

from models.student import (
    get_student_by_id,
    update_student_profile,
    update_resume_filename
)


from models.job import (
    get_all_open_jobs,
    get_job_by_id
)


from models.application import (
    get_applications_by_student,
    has_already_applied,
    create_application
)

from models.resume_analysis import (
    save_analysis,
    get_analyses_for_student,
    get_analysis_by_id
)


student_bp = Blueprint(
    "student",
    __name__,
    url_prefix="/student"
)



# =================================================
# DASHBOARD
# =================================================

@student_bp.route("/dashboard")
@login_required("student")
def dashboard():

    student = get_student_by_id(
    session["user_id"]
    )

    applications = get_applications_by_student(
        session["user_id"]
    )


    summary = {

        "total_applications":
            len(applications),

        "pending":
            sum(
                1 for a in applications
                if a["status"] == "Pending"
            ),

        "shortlisted":
            sum(
                1 for a in applications
                if a["status"] == "Shortlisted"
            ),

        "selected":
            sum(
                1 for a in applications
                if a["status"] == "Selected"
            )
    }


    return render_template(
        "student/dashboard.html",
        student=student,
        summary=summary,
        recent=applications[:5]
    )



# =================================================
# JOB LIST
# =================================================

@student_bp.route("/jobs")
@login_required("student")
def jobs():

    keyword = request.args.get(
        "q",
        ""
    ).strip()


    job_list = get_all_open_jobs(
        search_keyword=keyword
        if keyword else None
    )


    applied_ids = {

        a["job_id"]

        for a in get_applications_by_student(
            session["user_id"]
        )

    }


    student = get_student_by_id(
        session["user_id"]
    )


    has_resume = bool(
        student
        and
        student.get("resume_filename")
    )


    return render_template(
        "student/jobs.html",
        jobs=job_list,
        keyword=keyword,
        applied_ids=applied_ids,
        has_resume=has_resume
    )



# =================================================
# APPLY JOB
# =================================================

@student_bp.route(
    "/jobs/<int:job_id>/apply",
    methods=["POST"]
)
@login_required("student")
def apply(job_id):

    job = get_job_by_id(job_id)


    if not job:

        flash(
            "Job not available",
            "error"
        )

        return redirect(
            url_for("student.jobs")
        )


    if has_already_applied(
        session["user_id"],
        job_id
    ):

        flash(
            "Already applied.",
            "error"
        )

        return redirect(
            url_for("student.jobs")
        )


    create_application(
        session["user_id"],
        job_id
    )


    flash(
        "Application submitted!",
        "success"
    )


    return redirect(
        url_for("student.jobs")
    )



# =================================================
# APPLICATIONS
# =================================================

@student_bp.route("/applications")
@login_required("student")
def applications():

    data = get_applications_by_student(
        session["user_id"]
    )


    return render_template(
        "student/applications.html",
        applications=data
    )



# =================================================
# PROFILE
# =================================================

@student_bp.route(
    "/profile",
    methods=["GET","POST"]
)
@login_required("student")
def profile():

    if request.method == "GET":

        student = get_student_by_id(
            session["user_id"]
        )

        return render_template(
            "student/edit_profile.html",
            student=student
        )



    form = request.form

    cgpa = form.get("cgpa")
    phone = form.get("phone")

# Validate phone
    if not is_valid_phone(phone):
        flash("Invalid phone number.", "error")
        return redirect(url_for("student.profile"))

# Validate CGPA
    if not is_valid_cgpa(cgpa):
        flash("Invalid CGPA.", "error")
        return redirect(url_for("student.profile"))

    update_student_profile(

        student_id=session["user_id"],

        full_name=form.get("full_name"),

        phone=phone,

        branch=form.get("branch"),

        cgpa=cgpa,

        graduation_year=form.get("graduation_year"),

        resume_link=form.get("resume_link")

    )


    flash(
        "Profile updated.",
        "success"
    )


    return redirect(
        url_for("student.profile")
    )



# =================================================
# RESUME UPLOAD
# =================================================

@student_bp.route(
    "/resume/upload",
    methods=["POST"]
)
@login_required("student")
def upload_resume():


    file=request.files.get(
        "resume"
    )


    if not file or file.filename == "":
      flash("Please select a PDF resume.", "error")
      return redirect(url_for("student.dashboard"))

    if not file.filename.lower().endswith(".pdf"):
      flash("Only PDF files are allowed.", "error")
      return redirect(url_for("student.dashboard"))


    filename=secure_filename(
        file.filename
    )


    new_filename=f"""
student_{session['user_id']}
_{int(time.time())}
_{filename}
""".replace("\n","")


    path=os.path.join(

        current_app.config[
            "RESUME_UPLOAD_FOLDER"
        ],

        new_filename

    )


    file.save(path)


    update_resume_filename(
        session["user_id"],
        new_filename
    )


    flash(
        "Resume uploaded",
        "success"
    )


    return redirect(
        url_for("student.dashboard")
    )



# =================================================
# VIEW RESUME
# =================================================

@student_bp.route("/resume/view")
@login_required("student")
def view_resume():


    student = get_student_by_id(session["user_id"])

    if not student or not student.get("resume_filename"):
      flash("No resume uploaded.", "error")
      return redirect(url_for("student.dashboard"))

    resume_path = os.path.join(
      current_app.config["RESUME_UPLOAD_FOLDER"],
      student["resume_filename"]
    )

    if not os.path.exists(resume_path):
      flash("Resume file not found.", "error")
      return redirect(url_for("student.dashboard"))

    return send_from_directory(
      current_app.config["RESUME_UPLOAD_FOLDER"],
      student["resume_filename"]
    )



# =================================================
# ANALYSIS HISTORY
# =================================================

@student_bp.route("/resume/analyses")
@login_required("student")
def resume_analyses():


    analyses=get_analyses_for_student(
        session["user_id"]
    )


    return render_template(
        "student/resume_analyses.html",
        analyses=analyses
    )



# =================================================
# ATS ANALYSIS
# =================================================

@student_bp.route("/jobs/<int:job_id>/analyze")
@login_required("student")
def analyze_resume_route(job_id):

    # -----------------------------
    # Get Job
    # -----------------------------
    job = get_job_by_id(job_id)

    if not job:
        abort(404)

    # -----------------------------
    # Get Student
    # -----------------------------
    student = get_student_by_id(session["user_id"])

    if not student or not student.get("resume_filename"):
        flash("Please upload your resume first.", "error")
        return redirect(url_for("student.jobs"))

    # -----------------------------
    # Resume File Path
    # -----------------------------
    resume_path = os.path.join(
        current_app.config["RESUME_UPLOAD_FOLDER"],
        student["resume_filename"]
    )

    # Check if resume file exists
    if not os.path.exists(resume_path):
        flash("Resume file not found. Please upload again.", "error")
        return redirect(url_for("student.jobs"))

    # -----------------------------
    # Extract Resume Text
    # -----------------------------
    resume_text = extract_text_from_pdf(resume_path)

    if not resume_text:
        flash("Unable to read your resume.", "error")
        return redirect(url_for("student.jobs"))

    # -----------------------------
    # Prepare Job Description
    # -----------------------------
    job_text = f"""
    {job['title']}
    {job['description']}
    """

    # -----------------------------
    # Run ATS Analysis
    # -----------------------------
    result = analyze_resume(
        resume_text,
        job_text
    )

    if not result:
        flash("Resume analysis failed.", "error")
        return redirect(url_for("student.jobs"))

    # -----------------------------
    # Save Analysis
    # -----------------------------
    saved = save_analysis(
        session["user_id"],
        job_id,
        result
    )

    if not saved:
        flash(
            "Analysis generated but could not be saved.",
            "warning"
        )

    # -----------------------------
    # Show Result
    # -----------------------------
    return render_template(
        "student/resume_analyzer.html",
        job=job,
        result=result
    )


# =================================================
# VIEW PREVIOUS ANALYSIS
# =================================================

@student_bp.route("/resume-analysis/<int:analysis_id>")
@login_required("student")
def view_resume_analysis(analysis_id):

    analysis = get_analysis_by_id(
        analysis_id,
        session["user_id"]
    )

    if not analysis:
        flash("Analysis not found.", "error")
        return redirect(url_for("student.resume_analyses"))

    return render_template(
        "student/resume_analysis_detail.html",
        analysis=analysis
    )
