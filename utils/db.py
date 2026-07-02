"""
utils/db.py
-----------
Centralised database connection helper.

Why this file exists:
Every model file (student.py, job.py, etc.) needs to talk to MySQL.
Instead of repeating connection code everywhere, we define ONE function
here that all of them import and call. This follows the DRY principle
(Don't Repeat Yourself) and means if the DB host/credentials ever change,
we only update them in one place (config.py via .env).

We use mysql-connector-python (the official MySQL driver for Python)
rather than an ORM like SQLAlchemy, so that every SQL query in this
project is explicit and easy to explain line-by-line in interviews.
"""

import mysql.connector
from mysql.connector import Error
from config import Config


def get_db_connection():
    """
    Opens and returns a new MySQL connection using credentials from
    config.py (which itself reads from the .env file).

    Returns:
        mysql.connector.connection.MySQLConnection: an open connection,
        or None if the connection failed (caller must handle this).

    Why a new connection per call instead of one global connection?
    MySQL connections are not thread-safe. Flask can handle multiple
    requests concurrently (especially in production with multiple
    workers), so each request safely opens, uses, and closes its own
    connection. This is a common, simple pattern for small-to-medium
    Flask apps. (Larger apps would use a connection pool — mentioned
    in the README as a possible future improvement.)
    """
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
        )
        return connection
    except Error as e:
        # In production you'd log this with the `logging` module instead
        # of print(). Kept simple here for learning purposes.
        print(f"[DB ERROR] Could not connect to MySQL: {e}")
        return None
