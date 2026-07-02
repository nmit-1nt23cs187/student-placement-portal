"""
models/application.py
-----------------------
Data-access functions for the `applications` table — the many-to-many
link between students and jobs.
"""

from utils.db import get_db_connection


def has_already_applied(student_id, job_id):
    """Returns True if this student has already applied to this job."""
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT application_id FROM applications WHERE student_id=%s AND job_id=%s",
            (student_id, job_id)
        )
        exists = cursor.fetchone() is not None
        cursor.close()
        return exists
    finally:
        connection.close()


def create_application(student_id, job_id):
    """
    Inserts a new application row with default status 'Pending'.
    The UNIQUE(student_id, job_id) constraint in the database is our
    final safety net against duplicate applications even if two requests
    race each other — but we also check has_already_applied() first for
    a clean error message.
    """
    connection = get_db_connection()
    if connection is None:
        return None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO applications (student_id, job_id) VALUES (%s, %s)",
            (student_id, job_id)
        )
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    except Exception as e:
        print(f"[DB ERROR] create_application: {e}")
        return None
    finally:
        connection.close()


def get_applications_by_student(student_id):
    """
    All applications for one student, joined with job + company info,
    so the student's "My Applications" page can show job title, company
    name, and status without extra queries.
    """
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT a.application_id, a.status, a.applied_at,
                   j.job_id, j.title, j.location, j.job_type,
                   c.company_name
            FROM applications a
            JOIN jobs j ON a.job_id = j.job_id
            JOIN companies c ON j.company_id = c.company_id
            WHERE a.student_id = %s
            ORDER BY a.applied_at DESC
        """
        cursor.execute(query, (student_id,))
        applications = cursor.fetchall()
        cursor.close()
        return applications
    finally:
        connection.close()


def get_applicants_by_job(job_id):
    """
    All applications for one job, joined with student info — used by a
    company to view who applied to a specific job posting.
    """
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT a.application_id, a.status, a.applied_at,
                   s.student_id, s.full_name, s.email, s.phone,
                   s.branch, s.cgpa, s.resume_link
            FROM applications a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.job_id = %s
            ORDER BY a.applied_at ASC
        """
        cursor.execute(query, (job_id,))
        applicants = cursor.fetchall()
        cursor.close()
        return applicants
    finally:
        connection.close()


def update_application_status(application_id, new_status):
    """Used by a company to mark an applicant as Shortlisted / Rejected / Selected."""
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE applications SET status=%s WHERE application_id=%s",
            (new_status, application_id)
        )
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def application_belongs_to_company(application_id, company_id):
    """
    Security check: confirms the application's job actually belongs to
    the company trying to update its status.
    """
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        query = """
            SELECT a.application_id
            FROM applications a
            JOIN jobs j ON a.job_id = j.job_id
            WHERE a.application_id = %s AND j.company_id = %s
        """
        cursor.execute(query, (application_id, company_id))
        result = cursor.fetchone() is not None
        cursor.close()
        return result
    finally:
        connection.close()


def count_applications_for_job(job_id):
    connection = get_db_connection()
    if connection is None:
        return 0
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE job_id=%s", (job_id,))
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    finally:
        connection.close()
