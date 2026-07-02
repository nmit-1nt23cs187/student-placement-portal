from flask import Blueprint, render_template, redirect, url_for, flash

from utils.decorators import login_required

from models.admin import get_dashboard_stats
from models.student import get_all_students, delete_student
from models.company import get_all_companies, delete_company
from models.job import get_all_jobs_admin, delete_job

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# =========================================================
# DASHBOARD
# =========================================================
@admin_bp.route("/dashboard")
@login_required("admin")
def dashboard():
    stats = get_dashboard_stats()
    return render_template("admin/dashboard.html", stats=stats)


# =========================================================
# STUDENTS MANAGEMENT
# =========================================================
@admin_bp.route("/students")
@login_required("admin")
def manage_students():
    students = get_all_students()
    return render_template("admin/manage_students.html", students=students)


@admin_bp.route("/students/<int:student_id>/delete", methods=["POST"])
@login_required("admin")
def delete_student_route(student_id):

    success = delete_student(student_id)

    flash(
        "Student removed successfully." if success else "Failed to remove student.",
        "success" if success else "error"
    )

    return redirect(url_for("admin.manage_students"))


# =========================================================
# COMPANIES MANAGEMENT
# =========================================================
@admin_bp.route("/companies")
@login_required("admin")
def manage_companies():
    companies = get_all_companies()
    return render_template("admin/manage_companies.html", companies=companies)


@admin_bp.route("/companies/<int:company_id>/delete", methods=["POST"])
@login_required("admin")
def delete_company_route(company_id):

    success = delete_company(company_id)

    flash(
        "Company removed successfully." if success else "Failed to remove company.",
        "success" if success else "error"
    )

    return redirect(url_for("admin.manage_companies"))


# =========================================================
# JOBS MANAGEMENT
# =========================================================
@admin_bp.route("/jobs")
@login_required("admin")
def manage_jobs():
    jobs = get_all_jobs_admin()
    return render_template("admin/manage_jobs.html", jobs=jobs)


@admin_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required("admin")
def delete_job_route(job_id):

    success = delete_job(job_id)

    flash(
        "Job removed successfully." if success else "Failed to remove job.",
        "success" if success else "error"
    )

    return redirect(url_for("admin.manage_jobs"))