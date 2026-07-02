"""
create_admin.py
----------------
One-time command-line script to create a real admin account.

Why this script exists:
The admin role has no public "Register" page on purpose (see
routes/admin_routes.py) — in a real placement portal you don't want
anyone on the internet creating themselves an admin account. Instead,
admins are created by whoever controls the server, by running this
script directly.

This script re-uses the exact same `generate_password_hash()` function
the rest of the app uses (in models/student.py, models/company.py), so
the hash it produces is guaranteed to be in a format the app's own
`check_password_hash()` can verify — unlike a hash pasted in from
elsewhere, which can fail silently if library versions differ.

Usage:
    python create_admin.py
    (then follow the prompts)
"""

from getpass import getpass
from werkzeug.security import generate_password_hash
from utils.db import get_db_connection


def create_admin():
    username = input("Choose an admin username: ").strip()
    password = getpass("Choose an admin password: ")
    confirm = getpass("Confirm password: ")

    if not username or not password:
        print("Username and password cannot be empty.")
        return

    if password != confirm:
        print("Passwords do not match. Try again.")
        return

    password_hash = generate_password_hash(password)

    connection = get_db_connection()
    if connection is None:
        print("Could not connect to the database. Check your .env settings.")
        return

    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
            (username, password_hash),
        )
        connection.commit()
        cursor.close()
        print(f"Admin account '{username}' created successfully.")
        print("You can now log in at /admin/login.")
    except Exception as e:
        print(f"Could not create admin: {e}")
    finally:
        connection.close()


if __name__ == "__main__":
    create_admin()
