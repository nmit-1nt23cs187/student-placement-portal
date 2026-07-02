"""
app.py
------
Entry point of the Flask application.

This file is intentionally short. Its only jobs are to:
1. Create the Flask app instance.
2. Load configuration.
3. Register all blueprints (route groups).
4. Define a couple of top-level routes (home page, error handlers).
5. Start the development server when run directly.

All actual business logic lives in routes/, models/, and utils/ — this
separation (often called the "application factory" pattern in Flask) is
considered an industry best practice because it keeps app.py readable
even as the project grows.
"""

from flask import Flask, render_template, session, flash, redirect, url_for
import os

from config import Config
from routes.auth_routes import auth_bp
from routes.student_routes import student_bp
from routes.company_routes import company_bp
from routes.admin_routes import admin_bp
from routes.api_routes import api_bp


def create_app():
    """
    Application factory function.

    Why use a factory instead of creating `app = Flask(__name__)` at
    module level? It makes the app easier to test (you can create
    multiple app instances with different configs) and is the
    recommended pattern in Flask's own documentation for any project
    that will grow beyond a single file.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # Make sure the folder uploaded resumes get saved into actually
    # exists before any upload request arrives — without this, the
    # very first resume upload on a fresh clone of the repo would fail
    # with "No such file or directory".
    os.makedirs(app.config["RESUME_UPLOAD_FOLDER"], exist_ok=True)

    # Register each feature area's routes onto the main app.
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    @app.route("/")
    def home():
        """Public landing page with links to each role's login/register."""
        return render_template("index.html")

    @app.context_processor
    def inject_session_info():
        """
        Makes `session` data available to EVERY template automatically,
        without passing it manually in every render_template() call.
        Used by base.html to decide what to show in the navbar
        (e.g. "Login" vs "Dashboard / Logout").
        """
        return {
            "current_role": session.get("role"),
            "current_name": session.get("name"),
        }

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("500.html"), 500

    @app.errorhandler(413)
    def file_too_large(error):
        """
        Flask raises this automatically (via MAX_CONTENT_LENGTH in
        config.py) the moment an upload exceeds 5MB, BEFORE our route
        code even runs — so we can't flash+redirect from inside the
        route itself for this specific case. This handler catches it
        globally and sends the student back to their dashboard with a
        clear message instead of Flask's default raw error page.
        """
        flash("That file is too large. Please upload a PDF under 5MB.", "error")
        return redirect(url_for("student.dashboard"))

    return app


# Module-level `app` so commands like `flask run` (which looks for a
# variable named `app`) and `python app.py` both work.
app = create_app()

if __name__ == "__main__":
    # debug=True enables auto-reload + detailed error pages.
    # MUST be False/removed in any real production deployment.
    app.run(debug=True)
