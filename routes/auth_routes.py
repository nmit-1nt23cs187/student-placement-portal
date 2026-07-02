from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from models.student import (
    create_student,
    get_student_by_email,
    verify_student_password
)

from models.company import (
    create_company,
    get_company_by_email,
    verify_company_password
)

from models.admin import verify_admin_password

from utils.validators import (
    is_valid_email,
    is_valid_phone,
    is_strong_password,
    is_valid_cgpa,
    required_fields_present
)

auth_bp = Blueprint("auth", __name__)


# =========================================================
# STUDENT REGISTER
# =========================================================
@auth_bp.route("/student/register", methods=["GET", "POST"])
def student_register():

    if request.method == "GET":
        return render_template("student/register.html")

    form = request.form

    ok, missing = required_fields_present(
        form, ["full_name", "email", "password", "branch", "cgpa"]
    )
    if not ok:
        flash(f"'{missing}' is required.", "error")
        return redirect(url_for("auth.student_register"))

    email = form["email"].strip().lower()
    password = form["password"]

    if not is_valid_email(email):
        flash("Invalid email.", "error")
        return redirect(url_for("auth.student_register"))

    if not is_strong_password(password):
        flash("Weak password.", "error")
        return redirect(url_for("auth.student_register"))

    if not is_valid_cgpa(form["cgpa"]):
        flash("Invalid CGPA.", "error")
        return redirect(url_for("auth.student_register"))

    if not is_valid_phone(form.get("phone", "")):
        flash("Invalid phone number.", "error")
        return redirect(url_for("auth.student_register"))

    if get_student_by_email(email):
        flash("Email already exists.", "error")
        return redirect(url_for("auth.student_login"))

    new_id = create_student(
        full_name=form["full_name"].strip(),
        email=email,
        password=password,
        phone=form.get("phone", "").strip(),
        branch=form["branch"].strip(),
        cgpa=form["cgpa"],
        graduation_year=form.get("graduation_year") or None,
    )

    if not new_id:
        flash("Registration failed.", "error")
        return redirect(url_for("auth.student_register"))

    flash("Account created. Please login.", "success")
    return redirect(url_for("auth.student_login"))


# =========================================================
# STUDENT LOGIN
# =========================================================
@auth_bp.route("/student/login", methods=["GET", "POST"])
def student_login():

    if request.method == "GET":
        return render_template("student/login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    student = verify_student_password(email, password)

    if not student:
        flash("Invalid credentials.", "error")
        return redirect(url_for("auth.student_login"))

    session.clear()
    session["user_id"] = student["student_id"]
    session["role"] = "student"
    session["name"] = student["full_name"]

    flash(f"Welcome {student['full_name']}", "success")
    return redirect(url_for("student.dashboard"))


# =========================================================
# COMPANY REGISTER
# =========================================================
@auth_bp.route("/company/register", methods=["GET", "POST"])
def company_register():

    if request.method == "GET":
        return render_template("company/register.html")

    form = request.form

    ok, missing = required_fields_present(
        form, ["company_name", "email", "password"]
    )
    if not ok:
        flash(f"'{missing}' is required.", "error")
        return redirect(url_for("auth.company_register"))

    email = form["email"].strip().lower()
    password = form["password"]

    if not is_valid_email(email):
        flash("Invalid email.", "error")
        return redirect(url_for("auth.company_register"))

    if not is_strong_password(password):
        flash("Weak password.", "error")
        return redirect(url_for("auth.company_register"))

    if get_company_by_email(email):
        flash("Company already exists.", "error")
        return redirect(url_for("auth.company_login"))

    new_id = create_company(
        company_name=form["company_name"].strip(),
        email=email,
        password=password,
        website=form.get("website", "").strip(),
        description=form.get("description", "").strip(),
    )

    if not new_id:
        flash("Registration failed.", "error")
        return redirect(url_for("auth.company_register"))

    flash("Company created. Please login.", "success")
    return redirect(url_for("auth.company_login"))


# =========================================================
# COMPANY LOGIN
# =========================================================
@auth_bp.route("/company/login", methods=["GET", "POST"])
def company_login():

    if request.method == "GET":
        return render_template("company/login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    company = verify_company_password(email, password)

    if not company:
        flash("Invalid credentials.", "error")
        return redirect(url_for("auth.company_login"))

    session.clear()
    session["user_id"] = company["company_id"]
    session["role"] = "company"
    session["name"] = company["company_name"]

    flash("Welcome company!", "success")
    return redirect(url_for("company.dashboard"))


# =========================================================
# ADMIN LOGIN
# =========================================================
@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "GET":
        return render_template("admin/login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    admin = verify_admin_password(username, password)

    if not admin:
        flash("Invalid admin credentials.", "error")
        return redirect(url_for("auth.admin_login"))

    session.clear()
    session["user_id"] = admin["admin_id"]
    session["role"] = "admin"
    session["name"] = admin["username"]

    flash("Welcome admin!", "success")
    return redirect(url_for("admin.dashboard"))


# =========================================================
# LOGOUT
# =========================================================
@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("home"))