"""
models/company.py
------------------
Data-access functions for the `companies` table.
Same conventions as models/student.py — see that file's docstring.
"""

from utils.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


def create_company(company_name, email, password, website, description):
    connection = get_db_connection()
    if connection is None:
        return None

    password_hash = generate_password_hash(password)

    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO companies (company_name, email, password_hash, website, description)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (company_name, email, password_hash, website, description))
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    except Exception as e:
        print(f"[DB ERROR] create_company: {e}")
        return None
    finally:
        connection.close()


def get_company_by_email(email):
    connection = get_db_connection()
    if connection is None:
        return None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM companies WHERE email = %s", (email,))
        company = cursor.fetchone()
        cursor.close()
        return company
    finally:
        connection.close()


def get_company_by_id(company_id):
    connection = get_db_connection()
    if connection is None:
        return None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM companies WHERE company_id = %s", (company_id,))
        company = cursor.fetchone()
        cursor.close()
        return company
    finally:
        connection.close()


def get_all_companies():
    connection = get_db_connection()
    if connection is None:
        return []
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM companies ORDER BY created_at DESC")
        companies = cursor.fetchall()
        cursor.close()
        return companies
    finally:
        connection.close()


def delete_company(company_id):
    """Deletes a company. Its jobs (and those jobs' applications) cascade-delete."""
    connection = get_db_connection()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM companies WHERE company_id = %s", (company_id,))
        connection.commit()
        success = cursor.rowcount > 0
        cursor.close()
        return success
    finally:
        connection.close()


def verify_company_password(email, password):
    company = get_company_by_email(email)
    if company and check_password_hash(company["password_hash"], password):
        return company
    return None
