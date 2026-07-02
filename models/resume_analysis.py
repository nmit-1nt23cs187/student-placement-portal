"""
models/resume_analysis.py
---------------------------
Data-access functions for the `resume_analyses` table — stores the
result of running a student's resume against a specific job's
description through utils/resume_analyzer.py.

Why store the result at all (instead of just computing it fresh every
time and showing it)? Two reasons:
1. It gives the student a history they can look back on ("My Resume
   Analyses") instead of having to re-run it to remember a past score.
2. It's exactly the kind of "store the analysis in the database"
   requirement called out explicitly in the feature spec — and it's
   genuinely useful: an admin could later query this table to see
   which students are well-matched to which open roles.
"""

from utils.db import get_db_connection


def save_analysis(student_id, job_id, result):
    """
    Inserts a new analysis row, OR updates the existing one if this
    student has already analyzed their resume against this exact job
    before (enforced by a UNIQUE(student_id, job_id) constraint — see
    migrations/002_resume_analyzer.sql). This means re-running the
    analyzer after updating your resume always shows your latest
    result instead of piling up duplicate history rows for the same job.
    """
    connection = get_db_connection()
    if connection is None:
        return False

    matched_str = ",".join(result.get("resume_skills", []))
    missing_str = ",".join(result["missing_skills"])
    suggestions_str = " | ".join(result["suggestions"])

    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO resume_analyses
                (student_id, job_id, match_score, matched_skills, missing_skills, suggestions)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                match_score = VALUES(match_score),
                matched_skills = VALUES(matched_skills),
                missing_skills = VALUES(missing_skills),
                suggestions = VALUES(suggestions),
                analyzed_at = CURRENT_TIMESTAMP
        """
        cursor.execute(query, (
            student_id, job_id, result["match_score"],
            matched_str, missing_str, suggestions_str,
        ))
        connection.commit()
        cursor.close()
        return True
    except Exception as e:
        print(f"[DB ERROR] save_analysis: {e}")
        return False
    finally:
        connection.close()


def get_analyses_for_student(student_id):
    """
    Returns every saved analysis for a student, newest first, joined
    with job + company info so the dashboard can display "65% match —
    Backend Developer @ TechNova" without a second query per row.
    """
    connection = get_db_connection()
    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT ra.*, j.title, c.company_name
            FROM resume_analyses ra
            JOIN jobs j ON ra.job_id = j.job_id
            JOIN companies c ON j.company_id = c.company_id
            WHERE ra.student_id = %s
            ORDER BY ra.analyzed_at DESC
        """
        cursor.execute(query, (student_id,))
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        connection.close()
