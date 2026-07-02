from flask import Blueprint, request, jsonify, session

from utils.decorators import login_required
from utils.validators import (
    is_valid_email,
    is_strong_password,
    is_valid_cgpa,
    required_fields_present
)

from models.student import (
    create_student,
    get_student_by_email,
    verify_student_password
)

from models.job import get_all_open_jobs

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ---------------- REGISTER STUDENT ----------------
@api_bp.route("/register/student", methods=["POST"])
def register_student():
    data = request.get_json(silent=True) or {}

    ok, missing = required_fields_present(
        data,
        ["full_name", "email", "password", "branch", "cgpa"]
    )

    if not ok:
        return jsonify({"success": False, "message": f"{missing} required"}), 400

    if not is_valid_email(data["email"]):
        return jsonify({"success": False, "message": "Invalid email"}), 400

    if not is_strong_password(data["password"]):
        return jsonify({"success": False, "message": "Weak password"}), 400

    if not is_valid_cgpa(data["cgpa"]):
        return jsonify({"success": False, "message": "Invalid CGPA"}), 400

    if get_student_by_email(data["email"]):
        return jsonify({"success": False, "message": "Email already exists"}), 409

    student_id = create_student(
        full_name=data["full_name"],
        email=data["email"].lower(),
        password=data["password"],
        phone=data.get("phone", ""),
        branch=data["branch"],
        cgpa=data["cgpa"],
        graduation_year=data.get("graduation_year")
    )

    return jsonify({
        "success": True,
        "message": "Student registered",
        "data": {"student_id": student_id}
    }), 201


# ---------------- LOGIN STUDENT ----------------
@api_bp.route("/login/student", methods=["POST"])
def login_student():
    data = request.get_json(silent=True) or {}

    student = verify_student_password(
        data.get("email", "").lower(),
        data.get("password", "")
    )

    if not student:
        return jsonify({"success": False, "message": "Invalid credentials"}), 401

    session.clear()
    session["user_id"] = student["student_id"]
    session["role"] = "student"
    session["name"] = student["full_name"]

    return jsonify({
        "success": True,
        "message": "Login successful",
        "data": student
    }), 200


# ---------------- JOBS ----------------
@api_bp.route("/jobs", methods=["GET"])
def get_jobs():
    jobs = get_all_open_jobs()

    return jsonify({
        "success": True,
        "data": jobs
    }), 200