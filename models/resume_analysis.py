"""
models/resume_analysis.py
---------------------------
Data-access functions for the `resume_analyses` table.

Stores AI ATS resume analysis results:
- student
- job
- ATS score
- score breakdown
- matched skills
- missing skills
- suggestions
"""

from utils.db import get_db_connection



# -------------------------------------------------
# SAVE RESUME ANALYSIS
# -------------------------------------------------

def save_analysis(student_id, job_id, result):
    """
    Insert resume analysis result.

    Updates existing analysis if the same
    student-job combination already exists.
    """


    connection = get_db_connection()


    if connection is None:
        return False



    try:

        cursor = connection.cursor()



        # -----------------------------
        # Convert lists to strings
        # -----------------------------

        matched_skills = result.get(
            "matched_skills",
            []
        )


        missing_skills = result.get(
            "missing_skills",
            []
        )


        suggestions = result.get(
            "suggestions",
            []
        )



        if isinstance(matched_skills, list):

            matched_skills = ", ".join(
                matched_skills
            )



        if isinstance(missing_skills, list):

            missing_skills = ", ".join(
                missing_skills
            )



        if isinstance(suggestions, list):

            suggestions = " | ".join(
                suggestions
            )



        # -----------------------------
        # Scores
        # -----------------------------

        ats_score = result.get(
            "ats_score",
            0
        )


        skill_score = result.get(
            "skill_score",
            0
        )


        keyword_score = result.get(
            "keyword_score",
            0
        )


        section_score = result.get(
            "section_score",
            0
        )


        experience_score = result.get(
            "experience_score",
            0
        )


        education_score = result.get(
            "education_score",
            0
        )



        # -----------------------------
        # Insert Query
        # -----------------------------

        query = """

        INSERT INTO resume_analyses

        (

            student_id,

            job_id,

            match_score,


            skill_score,

            keyword_score,

            section_score,

            experience_score,

            education_score,


            matched_skills,

            missing_skills,

            suggestions

        )


        VALUES

        (

            %s,%s,%s,

            %s,%s,%s,%s,%s,

            %s,%s,%s

        )


        ON DUPLICATE KEY UPDATE


            match_score = VALUES(match_score),


            skill_score = VALUES(skill_score),


            keyword_score = VALUES(keyword_score),


            section_score = VALUES(section_score),


            experience_score = VALUES(experience_score),


            education_score = VALUES(education_score),


            matched_skills = VALUES(matched_skills),


            missing_skills = VALUES(missing_skills),


            suggestions = VALUES(suggestions),


            analyzed_at = CURRENT_TIMESTAMP

        """



        cursor.execute(

            query,

            (

                student_id,

                job_id,

                ats_score,


                skill_score,

                keyword_score,

                section_score,

                experience_score,

                education_score,


                matched_skills,

                missing_skills,

                suggestions

            )

        )



        connection.commit()



        cursor.close()


        return True



    except Exception as e:


        print(
            f"[DB ERROR] save_analysis: {e}"
        )


        return False



    finally:

        connection.close()





# -------------------------------------------------
# GET STUDENT ANALYSIS HISTORY
# -------------------------------------------------

def get_analyses_for_student(student_id):

    """
    Returns all previous resume analyses.

    Includes:
    - job details
    - ATS score
    - score breakdown
    - skills
    - suggestions
    """



    connection = get_db_connection()



    if connection is None:

        return []



    try:


        cursor = connection.cursor(
            dictionary=True
        )



        query = """

        SELECT


            ra.analysis_id,


            ra.job_id,


            ra.match_score,


            ra.skill_score,


            ra.keyword_score,


            ra.section_score,


            ra.experience_score,


            ra.education_score,


            ra.matched_skills,


            ra.missing_skills,


            ra.suggestions,


            ra.analyzed_at,



            j.title AS job_title,


            c.company_name



        FROM resume_analyses ra



        JOIN jobs j

        ON ra.job_id = j.job_id



        JOIN companies c

        ON j.company_id = c.company_id



        WHERE ra.student_id = %s



        ORDER BY ra.analyzed_at DESC



        """



        cursor.execute(

            query,

            (student_id,)

        )



        analyses = cursor.fetchall()



        cursor.close()



        return analyses




    except Exception as e:


        print(
            f"[DB ERROR] get_analyses_for_student: {e}"
        )


        return []



    finally:

        connection.close()
def get_analysis_by_id(
        analysis_id,
        student_id
):

    connection = get_db_connection()


    if connection is None:
        return None


    try:

        cursor = connection.cursor(
            dictionary=True
        )


        query = """

        SELECT

            ra.analysis_id,

            ra.match_score,

            ra.skill_score,

            ra.keyword_score,

            ra.section_score,

            ra.experience_score,

            ra.education_score,


            ra.matched_skills,

            ra.missing_skills,

            ra.suggestions,


            ra.analyzed_at,


            j.title AS job_title,


            c.company_name


        FROM resume_analyses ra


        JOIN jobs j

        ON ra.job_id = j.job_id


        JOIN companies c

        ON j.company_id = c.company_id


        WHERE

            ra.analysis_id=%s

        AND

            ra.student_id=%s

        """


        cursor.execute(
            query,
            (
                analysis_id,
                student_id
            )
        )


        data = cursor.fetchone()


        cursor.close()


        return data



    except Exception as e:

        print(
            f"[DB ERROR] get_analysis_by_id: {e}"
        )

        return None



    finally:

        connection.close()