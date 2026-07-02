"""
models/student.py
------------------
Data-access functions for the `students` table.

Naming convention used throughout models/:
- create_*  -> INSERT
- get_*     -> SELECT one row
- get_all_* -> SELECT many rows
- update_*  -> UPDATE
- delete_*  -> DELETE

Every function opens its own connection (via utils.db.get_db_connection),
runs ONE parameterised query, then closes the connection/cursor. We never
build SQL with string formatting (e.g. f"...{email}...") because that
opens the door to SQL injection — we always use %s placeholders and pass
values separately, letting the MySQL driver escape them safely.
"""

from utils.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


def create_student(full_name, email, password, phone, branch, cgpa, graduation_year):
    """Inserts a new student row. Returns the new student_id, or None on failure."""
    connection = get_db_connection()
    if connection is None:
        return None

    password_hash = generate_password_hash(password)

    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO students
                (full_name, email, password_hash, phone, branch, cgpa, graduation_year)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (full_name, email, password_hash, phone, branch, cgpa, graduation_year))
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    except Exception as e:
        print(f"[DB ERROR] create_student: {e}")
        return None
    finally:
        connection.close()


def get_student_by_email(email):
    """Returns a dict for the student row matching `email`, or None if not found."""
    connection = get_db_connection()
    if connection is None:
        return None

    try:
        # dictionary=True makes cursor.fetchone() return a dict like
        # {"student_id": 1, "full_name": "...", ...} instead of a plain tuple.
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE email = %s", (email,))
        student = cursor.fetchone()
        cursor.close()
        return student
    finally:
        connection.close()


def get_student_by_id(student_id):
    """Returns a dict for the student row matching `student_id`, or None."""
    connection = get_db_connection()
    if connection is None:
        return None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
        student = cursor.fetchone()
        cursor.close()
        return student
    finally:
        connection.close()


def get_all_students():
    """Returns a list of all students (used by the Admin module)."""
    connection = get_db_connection()
    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students ORDER BY created_at DESC")
        students = cursor.fetchall()
        cursor.close()
        return students
    finally:
        connection.close()


def update_student_profile(student_id, full_name, phone, branch, cgpa, graduation_year, resume_link):
    """Updates editable profile fields. Email/password are changed via separate flows."""
    connection = get_db_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()
        query = """
            UPDATE students
            SET full_name = %s, phone = %s, branch = %s,
                cgpa = %s, graduation_year = %s, resume_link = %s
            WHERE student_id = %s
        """
        cursor.execute(query, (full_name, phone, branch, cgpa, graduation_year, resume_link, student_id))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def update_resume_filename(student_id, filename):
    """
    Updates ONLY the uploaded-resume filename + upload timestamp for a
    student. Kept as its own function rather than folded into
    update_student_profile() above, so the existing profile-edit form
    (and every place that already calls update_student_profile with its
    current argument list) keeps working completely unchanged.
    """
    connection = get_db_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()
        query = """
            UPDATE students
            SET resume_filename = %s, resume_uploaded_at = NOW()
            WHERE student_id = %s
        """
        cursor.execute(query, (filename, student_id))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def delete_student(student_id):
    """Deletes a student row. Their applications are auto-deleted via ON DELETE CASCADE."""
    connection = get_db_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def verify_student_password(email, password):
    """
    Looks up a student by email and checks the password against the
    stored hash. Returns the student dict on success, or None on failure.

    check_password_hash() re-hashes the plaintext password with the SAME
    salt/algorithm stored in the hash and compares the result — the
    plaintext password is never stored or compared directly.
    """
    student = get_student_by_email(email)
    if student and check_password_hash(student["password_hash"], password):
        return student
    return None
