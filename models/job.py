"""
models/job.py
-------------
Data-access functions for the `jobs` table.

Several functions here use SQL JOINs — combining rows from `jobs` and
`companies` (or `applications`) in a single query — so the caller gets
all the information it needs in one round trip to the database, instead
of running a separate query per job to fetch the company name.
"""

from utils.db import get_db_connection


def create_job(company_id, title, description, location, job_type, salary, min_cgpa, eligible_branches):
    connection = get_db_connection()
    if connection is None:
        return None
    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO jobs
                (company_id, title, description, location, job_type, salary, min_cgpa, eligible_branches)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (company_id, title, description, location, job_type, salary, min_cgpa, eligible_branches))
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    finally:
        connection.close()


def get_job_by_id(job_id):
    """Returns one job, joined with its company's name, as a dict."""
    connection = get_db_connection()
    if connection is None:
        return None
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT j.*, c.company_name
            FROM jobs j
            JOIN companies c ON j.company_id = c.company_id
            WHERE j.job_id = %s
        """
        cursor.execute(query, (job_id,))
        job = cursor.fetchone()
        cursor.close()
        return job
    finally:
        connection.close()


def get_all_open_jobs(search_keyword=None):
    """
    Returns all jobs with status='Open', joined with company name,
    newest first. If `search_keyword` is provided, filters jobs whose
    title, location, or company name contains that keyword
    (case-insensitive, using SQL LIKE).
    """
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        base_query = """
            SELECT j.*, c.company_name
            FROM jobs j
            JOIN companies c ON j.company_id = c.company_id
            WHERE j.status = 'Open'
        """
        params = []
        if search_keyword:
            base_query += " AND (j.title LIKE %s OR j.location LIKE %s OR c.company_name LIKE %s)"
            like_term = f"%{search_keyword}%"
            params = [like_term, like_term, like_term]

        base_query += " ORDER BY j.posted_at DESC"
        cursor.execute(base_query, params)
        jobs = cursor.fetchall()
        cursor.close()
        return jobs
    finally:
        connection.close()


def get_jobs_by_company(company_id):
    """All jobs (open or closed) posted by one company — for their dashboard."""
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM jobs WHERE company_id = %s ORDER BY posted_at DESC",
            (company_id,)
        )
        jobs = cursor.fetchall()
        cursor.close()
        return jobs
    finally:
        connection.close()


def update_job(job_id, title, description, location, job_type, salary, min_cgpa, eligible_branches, status):
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        query = """
            UPDATE jobs
            SET title=%s, description=%s, location=%s, job_type=%s,
                salary=%s, min_cgpa=%s, eligible_branches=%s, status=%s
            WHERE job_id=%s
        """
        cursor.execute(query, (title, description, location, job_type, salary, min_cgpa, eligible_branches, status, job_id))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def delete_job(job_id):
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM jobs WHERE job_id = %s", (job_id,))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def get_all_jobs_admin():
    """All jobs in the system with company name — used by the Admin module."""
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT j.*, c.company_name
            FROM jobs j JOIN companies c ON j.company_id = c.company_id
            ORDER BY j.posted_at DESC
        """
        cursor.execute(query)
        jobs = cursor.fetchall()
        cursor.close()
        return jobs
    finally:
        connection.close()


def job_belongs_to_company(job_id, company_id):
    """
    Security check: confirms a job actually belongs to the company trying
    to edit/delete it. Prevents Company A from editing Company B's job by
    guessing/changing the job_id in a request.
    """
    job = get_job_by_id(job_id)
    return job is not None and job["company_id"] == company_id
