"""
utils/decorators.py
--------------------
Custom decorators used to protect routes that require login.

A decorator is a function that wraps another function to add extra
behaviour (here: "check the session before running the view function").
This avoids copy-pasting the same "if not logged in, redirect" check
into every single protected route.
"""

from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, request


def login_required(role):
    """
    Factory function that returns a decorator restricting a route to a
    specific role: "student", "company", or "admin".

    Usage:
        @app.route("/student/dashboard")
        @login_required("student")
        def dashboard():
            ...

    How it works internally:
    1. login_required("student") runs immediately and returns `decorator`.
    2. `decorator` is then applied to the view function, wrapping it in
       `wrapped_view`.
    3. Every time the route is hit, Flask actually calls `wrapped_view`
       first, which checks session data BEFORE the real view ever runs.
    """
    def decorator(view_func):
        @wraps(view_func)  # preserves the original function's name/docstring
        def wrapped_view(*args, **kwargs):
            user_role = session.get("role")
            user_id = session.get("user_id")

            if not user_id or user_role != role:
                # If the request expects JSON (an API call), respond with
                # a JSON error instead of redirecting to an HTML page.
                if request.path.startswith("/api/"):
                    return jsonify({"success": False, "message": "Authentication required."}), 401

                flash("Please log in to continue.", "error")
                return redirect(url_for(f"auth.{role}_login"))

            return view_func(*args, **kwargs)
        return wrapped_view
    return decorator
