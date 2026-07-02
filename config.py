"""
config.py
---------
Centralised configuration for the Flask application.

Why this file exists:
Hard-coding values like the secret key or database password directly inside
app.py is a bad practice because:
1. It mixes configuration with logic, making the app harder to maintain.
2. Secrets would get committed to GitHub if not separated out.

Instead, every secret/setting is read from environment variables (via a
.env file, which is git-ignored) using python-dotenv. This is the same
pattern used in real production Flask apps.
"""

import os
from dotenv import load_dotenv

# Load variables from a .env file (if present) into the environment.
load_dotenv()


class Config:
    """Base configuration class used by the Flask app factory."""

    # Used by Flask to sign session cookies. If this leaks, attackers can
    # forge sessions, so it MUST come from an environment variable, never
    # hard-coded in source control.
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    # MySQL connection details
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "placement_portal")

    # Session cookie settings (basic hardening)
    SESSION_COOKIE_HTTPONLY = True   # JS on the page cannot read the cookie
    SESSION_COOKIE_SAMESITE = "Lax"  # mitigates basic CSRF on cookie sending

    # ------------------------------------------------------------------
    # Resume upload settings (Resume Analyzer feature)
    # ------------------------------------------------------------------
    # Stored under the Flask "instance folder" — a directory meant for
    # files that vary per-deployment and should NOT be committed to git
    # (it's already listed in .gitignore) or served directly as a
    # static file (uploaded PDFs are only readable through the
    # @login_required-protected routes in student_routes.py).
    RESUME_UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance", "uploads", "resumes")
    RESUME_ALLOWED_EXTENSIONS = {"pdf"}

    # Flask aborts any upload bigger than this with a 413 error
    # (handled gracefully in app.py) BEFORE it's fully read into memory
    # -- this protects the server from someone trying to upload a huge
    # file to exhaust disk/memory.
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
