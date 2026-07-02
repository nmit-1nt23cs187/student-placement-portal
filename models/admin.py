"""
models/admin.py
----------------
Data-access functions for the `admins` table, plus the aggregate
statistics queries used by the Admin Dashboard.
"""

from utils.db import get_db_connection
from werkzeug.security import check_password_hash


# ==========================================================
# ADMIN AUTHENTICATION
# ==========================================================

def get_admin_by_username(username):
    connection = get_db_connection()
    if connection is None:
        return None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM admins WHERE username = %s",
            (username,)
        )

        admin = cursor.fetchone()
        cursor.close()

        return admin

    finally:
        connection.close()


def verify_admin_password(username, password):
    admin = get_admin_by_username(username)

    if admin and check_password_hash(admin["password_hash"], password):
        return admin

    return None


# ==========================================================
# ADMIN DASHBOARD STATISTICS
# ==========================================================

def get_dashboard_stats():

    connection = get_db_connection()

    if connection is None:
        return {}

    try:

        cursor = connection.cursor()

        # -----------------------------
        # Students
        # -----------------------------
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        # -----------------------------
        # Companies
        # -----------------------------
        cursor.execute("SELECT COUNT(*) FROM companies")
        total_companies = cursor.fetchone()[0]

        # -----------------------------
        # Open Jobs
        # -----------------------------
        cursor.execute(
            "SELECT COUNT(*) FROM jobs WHERE status='Open'"
        )
        open_jobs = cursor.fetchone()[0]

        # -----------------------------
        # Closed Jobs
        # -----------------------------
        cursor.execute(
            "SELECT COUNT(*) FROM jobs WHERE status='Closed'"
        )
        closed_jobs = cursor.fetchone()[0]

        # -----------------------------
        # Total Jobs
        # -----------------------------
        cursor.execute("SELECT COUNT(*) FROM jobs")
        total_jobs = cursor.fetchone()[0]

        # -----------------------------
        # Total Applications
        # -----------------------------
        cursor.execute("SELECT COUNT(*) FROM applications")
        total_applications = cursor.fetchone()[0]

        # -----------------------------
        # Pending Applications
        # -----------------------------
        cursor.execute("""
            SELECT COUNT(*)
            FROM applications
            WHERE status='Pending'
        """)
        pending = cursor.fetchone()[0]

        # -----------------------------
        # Shortlisted Applications
        # -----------------------------
        cursor.execute("""
            SELECT COUNT(*)
            FROM applications
            WHERE status='Shortlisted'
        """)
        shortlisted = cursor.fetchone()[0]

        # -----------------------------
        # Selected Applications
        # -----------------------------
        cursor.execute("""
            SELECT COUNT(*)
            FROM applications
            WHERE status='Selected'
        """)
        selected = cursor.fetchone()[0]

        # -----------------------------
        # Rejected Applications
        # -----------------------------
        cursor.execute("""
            SELECT COUNT(*)
            FROM applications
            WHERE status='Rejected'
        """)
        rejected = cursor.fetchone()[0]

        # -----------------------------
        # Status Breakdown
        # -----------------------------
        cursor.execute("""
            SELECT status, COUNT(*)
            FROM applications
            GROUP BY status
        """)

        status_breakdown = dict(cursor.fetchall())

        # -----------------------------
        # Placement Rate
        # -----------------------------
        placement_rate = (
            round((selected / total_applications) * 100, 2)
            if total_applications > 0
            else 0
        )

        cursor.close()

        return {
            "total_students": total_students,
            "total_companies": total_companies,
            "open_jobs": open_jobs,
            "closed_jobs": closed_jobs,
            "total_jobs": total_jobs,
            "total_applications": total_applications,
            "pending": pending,
            "shortlisted": shortlisted,
            "selected": selected,
            "rejected": rejected,
            "placement_rate": placement_rate,
            "status_breakdown": status_breakdown,
        }

    finally:
        connection.close()