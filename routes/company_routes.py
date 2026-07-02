"""
routes/company_routes.py
--------------------------
All routes a logged-in COMPANY can access:
dashboard, job CRUD, and applicant management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from utils.decorators import login_required

from models.job import (
    create_job,
    get_jobs_by_company,
    get_job_by_id,
    update_job,
    delete_job,
    job_belongs_to_company
)

from models.application import (
    get_applicants_by_job,
    update_application_status,
    application_belongs_to_company,
    count_applications_for_job
)

company_bp = Blueprint("company", __name__, url_prefix="/company")


# ---------------- DASHBOARD ----------------
@company_bp.route("/dashboard")
@login_required("company")
def dashboard():
    jobs = get_jobs_by_company(session["user_id"])

    for job in jobs:
        job["applicant_count"] = count_applications_for_job(job["job_id"])

    summary = {
        "total_jobs": len(jobs),
        "open_jobs": sum(1 for j in jobs if j.get("status") == "Open"),
        "total_applicants": sum(j.get("applicant_count", 0) for j in jobs),
    }

    return render_template("company/dashboard.html", jobs=jobs, summary=summary)


# ---------------- POST JOB ----------------
@company_bp.route("/jobs/post", methods=["GET", "POST"])
@login_required("company")
def post_job():

    if request.method == "GET":
        return render_template("company/post_job.html")

    form = request.form

    title = form.get("title", "").strip()
    description = form.get("description", "").strip()

    if not title or not description:
        flash("Title and description are required.", "error")
        return redirect(url_for("company.post_job"))

    new_id = create_job(
        company_id=session["user_id"],
        title=title,
        description=description,
        location=form.get("location", "").strip(),
        job_type=form.get("job_type", "Full-Time"),
        salary=form.get("salary", "").strip(),
        min_cgpa=float(form.get("min_cgpa") or 0),
        eligible_branches=form.get("eligible_branches", "All").strip(),
    )

    if new_id:
        flash("Job posted successfully!", "success")
    else:
        flash("Could not post job. Try again.", "error")

    return redirect(url_for("company.dashboard"))


# ---------------- EDIT JOB ----------------
@company_bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@login_required("company")
def edit_job(job_id):

    if not job_belongs_to_company(job_id, session["user_id"]):
        flash("Unauthorized access.", "error")
        return redirect(url_for("company.dashboard"))

    job = get_job_by_id(job_id)

    if request.method == "GET":
        return render_template("company/edit_job.html", job=job)

    form = request.form

    success = update_job(
        job_id=job_id,
        title=form.get("title", "").strip(),
        description=form.get("description", "").strip(),
        location=form.get("location", "").strip(),
        job_type=form.get("job_type", "Full-Time"),
        salary=form.get("salary", "").strip(),
        min_cgpa=float(form.get("min_cgpa") or 0),
        eligible_branches=form.get("eligible_branches", "All").strip(),
        status=form.get("status", "Open"),
    )

    flash(
        "Job updated successfully." if success else "Update failed.",
        "success" if success else "error"
    )

    return redirect(url_for("company.dashboard"))


# ---------------- DELETE JOB ----------------
@company_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required("company")
def delete_job_route(job_id):

    if not job_belongs_to_company(job_id, session["user_id"]):
        flash("Unauthorized action.", "error")
        return redirect(url_for("company.dashboard"))

    success = delete_job(job_id)

    flash(
        "Job deleted successfully." if success else "Delete failed.",
        "success" if success else "error"
    )

    return redirect(url_for("company.dashboard"))


# ---------------- VIEW APPLICANTS ----------------
@company_bp.route("/jobs/<int:job_id>/applicants")
@login_required("company")
def view_applicants(job_id):

    if not job_belongs_to_company(job_id, session["user_id"]):
        flash("Unauthorized access.", "error")
        return redirect(url_for("company.dashboard"))

    job = get_job_by_id(job_id)
    applicants = get_applicants_by_job(job_id)

    return render_template(
        "company/applicants.html",
        job=job,
        applicants=applicants
    )


# ---------------- UPDATE APPLICATION STATUS ----------------
@company_bp.route("/applications/<int:application_id>/status", methods=["POST"])
@login_required("company")
def update_status(application_id):

    if not application_belongs_to_company(application_id, session["user_id"]):
        flash("Unauthorized action.", "error")
        return redirect(url_for("company.dashboard"))

    new_status = request.form.get("status")

    allowed_status = ("Pending", "Shortlisted", "Rejected", "Selected")
    if new_status not in allowed_status:
        flash("Invalid status selected.", "error")
        return redirect(request.referrer or url_for("company.dashboard"))

    update_application_status(application_id, new_status)

    flash("Application status updated.", "success")
    return redirect(request.referrer or url_for("company.dashboard"))