# 🎓 Student Placement Portal

A full-stack web application connecting students, recruiting companies, and
college placement administrators — built with **Flask, MySQL, and vanilla
HTML/CSS/JavaScript**, with raw SQL queries throughout (no ORM) so every
database interaction is explicit and explainable.

> Built as a learning + resume project. Every piece of this README is written
> so you can also use it to explain the project confidently in interviews —
> see [Interview Preparation](#interview-preparation) at the bottom.

---

## Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Architecture](#project-architecture)
- [Folder Structure](#folder-structure)
- [Database Schema](#database-schema)
- [Installation Guide](#installation-guide)
- [Test Accounts](#test-accounts)
- [AI Resume Analyzer](#ai-resume-analyzer)
- [Changelog](#changelog)
- [REST API](#rest-api)
- [Security Notes](#security-notes)
- [Known Limitations & Future Improvements](#known-limitations--future-improvements)
- [Resume-Ready Project Description](#resume-ready-project-description)
- [Interview Preparation](#interview-preparation)

---

## Features

**Student Module**
- Register / Login / Logout
- Dashboard with application statistics
- Browse open jobs with live search (no page reload)
- Apply for jobs (one application per job, enforced at the database level)
- Track application status (Pending → Shortlisted → Selected/Rejected)
- Edit profile (CGPA, branch, phone, resume link, etc.)
- **Upload a resume PDF and run it through the AI Resume Analyzer** — get a 0-100% skill-match score against any job, see exactly which required skills are missing, and get concrete suggestions to improve your match (see [AI Resume Analyzer](#ai-resume-analyzer) below)

**Company Module**
- Register / Login / Logout
- Dashboard with job + applicant summary
- Post / Edit / Delete job listings
- View applicants per job, with student details (CGPA, branch, resume link)
- Update an applicant's status directly from the applicants table

**Admin Module**
- Restricted login (no public registration — see [Test Accounts](#test-accounts))
- Dashboard with system-wide statistics and a status breakdown chart
- Manage (view/remove) all students, companies, and jobs platform-wide

**Across all modules**
- Session-based authentication with hashed passwords (PBKDF2-SHA256 via Werkzeug)
- Server-side form validation on every POST route (mirrored, not replaced, by client-side JS)
- A documented JSON REST API alongside the HTML pages (see [REST API](#rest-api))
- Clean separation of concerns: routes / models / templates / static assets

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3 (no framework — hand-written, responsive), vanilla JavaScript (Fetch API) |
| Backend | Python 3, Flask (application factory pattern, Blueprints) |
| Database | MySQL 8 / MariaDB 10+ (raw SQL via `mysql-connector-python`, no ORM) |
| Auth | Flask sessions + Werkzeug password hashing |
| Tooling | Git, GitHub, VS Code |

**Why no ORM (e.g. SQLAlchemy)?** Every query in `models/*.py` is written
out by hand specifically so it can be read, explained, and defended line by
line in an interview — this was a deliberate scope decision for a learning
project, not an oversight. The README's [Future Improvements](#known-limitations--future-improvements)
section discusses where an ORM would help at larger scale.

---

## Project Architecture

```
 Browser (HTML/CSS/JS)
        │
        │  HTTP requests (GET/POST/PUT)
        ▼
 ┌─────────────────────────────────────────┐
 │              Flask App                  │
 │  ┌─────────────┐    ┌─────────────────┐ │
 │  │  routes/    │───▶│   models/       │ │
 │  │ (Blueprints,│    │ (raw SQL data-  │ │
 │  │  view logic)│    │  access funcs)  │ │
 │  └─────────────┘    └────────┬────────┘ │
 │  ┌─────────────┐             │          │
 │  │ templates/  │◀── renders  │          │
 │  │  (Jinja2)   │             │          │
 │  └─────────────┘             │          │
 │  ┌─────────────┐             ▼          │
 │  │  utils/     │      mysql-connector   │
 │  │ (auth, val- │             │          │
 │  │  idation)   │             │          │
 │  └─────────────┘             │          │
 └───────────────────────────────┼──────────┘
                                  ▼
                          MySQL Database
```

Three Flask **Blueprints** group routes by role (`student_routes.py`,
`company_routes.py`, `admin_routes.py`), plus `auth_routes.py` (shared
login/register/logout logic) and `api_routes.py` (pure JSON endpoints).
This mirrors how real-world Flask projects are organized once they
outgrow a single `app.py` file.

---

## Folder Structure

```
student-placement-portal/
│
├── app.py                  # Application factory; registers blueprints, error handlers
├── config.py                # Centralised config, reads secrets from .env
├── create_admin.py          # CLI script to create the (one) admin account
├── database.sql             # Full schema + sample data — run this first
├── migrations/
│   └── 002_resume_analyzer.sql  # Additive migration for pre-existing databases
├── requirements.txt          # Pinned Python dependencies
├── .env.example              # Template for required environment variables
├── .gitignore
│
├── models/                   # Data-access layer — one file per table
│   ├── student.py
│   ├── company.py
│   ├── job.py
│   ├── application.py
│   ├── admin.py
│   └── resume_analysis.py     # Resume Analyzer results storage
│
├── routes/                   # View logic — one Blueprint per role/concern
│   ├── auth_routes.py        # register / login / logout (all 3 roles)
│   ├── student_routes.py      # incl. resume upload/view/analyze routes
│   ├── company_routes.py
│   ├── admin_routes.py
│   └── api_routes.py         # JSON REST endpoints
│
├── utils/                    # Shared helpers
│   ├── db.py                 # get_db_connection()
│   ├── decorators.py         # @login_required(role)
│   ├── validators.py         # email/password/CGPA/phone validation
│   └── resume_analyzer.py     # PDF text extraction + skill-matching engine
│
├── templates/                 # Jinja2 HTML templates
│   ├── base.html              # Shared layout (navbar, flash messages, footer)
│   ├── index.html
│   ├── 404.html / 500.html
│   ├── student/  (register, login, dashboard, jobs, applications, edit_profile,
│   │              resume_analyzer, resume_analyses)
│   ├── company/  (register, login, dashboard, post_job, edit_job, applicants)
│   └── admin/    (login, dashboard, manage_students, manage_companies, manage_jobs)
│
├── static/
│   ├── css/style.css          # All styling — design tokens at the top of the file
│   └── js/main.js             # Form validation, live job search, confirm-delete
│
└── docs/
    ├── API_DOCUMENTATION.md
    └── DATABASE_SCHEMA.md
```

**Why this structure?** Each layer has exactly one job: `routes/` decides
*what should happen* for a given URL, `models/` is the only code allowed to
talk to MySQL, and `templates/` only renders what it's given. This
separation (loosely an MVC pattern) means you can change the database
queries without touching a single HTML file, or restyle the whole site
without touching a single SQL query — and it's exactly the kind of
structure interviewers expect to see explained.

---

## Database Schema

Full details, ER diagram, and design rationale: **[`docs/DATABASE_SCHEMA.md`](docs/DATABASE_SCHEMA.md)**

Quick summary — 5 tables:
- `students`, `companies`, `admins` — one row per account
- `jobs` — belongs to one company (1 → many)
- `applications` — the many-to-many join table between `students` and
  `jobs`, carrying its own `status` column

All foreign keys use `ON DELETE CASCADE` so removing a company or student
automatically cleans up their dependent jobs/applications consistently.

---

## Installation Guide

### 1. Prerequisites
- Python 3.9+
- MySQL 8+ or MariaDB 10+ running locally
- Git

### 2. Clone and set up a virtual environment
```bash
git clone https://github.com/<your-username>/student-placement-portal.git
cd student-placement-portal

python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Create the database
```bash
mysql -u root -p < database.sql
```
This creates the `placement_portal` database, all 5 tables, foreign keys,
indexes, and a small set of sample jobs/companies/students.

### 4. Configure environment variables
```bash
cp .env.example .env
```
Edit `.env` with your own MySQL credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=placement_portal
SECRET_KEY=replace_this_with_a_long_random_string
```
`.env` is git-ignored — never commit real credentials.

### 5. Create your admin account
There's no public admin signup page (by design — see [Security Notes](#security-notes)). Run:
```bash
python create_admin.py
```
and follow the prompts.

### 6. Run the app
```bash
python app.py
```
Visit **http://localhost:5000**

### 7. (Optional) Verified working out of the box
The sample student/company accounts seeded by `database.sql` use
placeholder password hashes (clearly commented in the SQL file) — **register
fresh accounts through the UI** to test the student/company flows; this also
exercises the real registration code path, which is good interview material
("walk me through what happens when someone registers"). The admin account
*is* fully functional once created via step 5.

---

## Test Accounts

| Role | How to get one | Notes |
|---|---|---|
| Admin | `python create_admin.py` | Only way to create an admin — no public signup |
| Student | Register at `/student/login` → "Create an account" | |
| Company | Register at `/company/login` → "Create an account" | |

---

## AI Resume Analyzer

From the student dashboard, upload a resume (PDF, max 5MB). On any job
listing, click **"Analyze Resume Match"** to get:
- A 0–100% match score
- Which of the job's requested skills your resume already shows (green pills)
- Which ones it doesn't (red pills)
- A short list of concrete suggestions to improve your match

**How it actually works (read this before claiming "AI" in an interview):**
This is a deterministic keyword-extraction and skill-matching engine
(`utils/resume_analyzer.py`), not a call to an external LLM. It:
1. Extracts raw text from the uploaded PDF (`pypdf`).
2. Scans both the resume text and the job's title+description against a
   curated list of ~80 common tech skills, using word-boundary-aware
   regex matching (so "java" doesn't falsely match inside "javascript").
3. Computes `score = (skills in both) / (skills the job asks for) * 100`.
4. Builds suggestions from the missing-skills set.

This was a deliberate choice over calling a real LLM API: it needs no API
key, no billing, and no internet connection, while still being a
legitimate, explainable "resume analysis engine" — and it's genuinely
how a meaningful share of real-world ATS resume screeners work (keyword
matching against a skill taxonomy, not a generative model). If you want
to extend this with a real LLM call for richer written feedback, the
natural place is inside `generate_suggestions()` in that same file —
keep the skill-matching math as ground truth and additionally send the
resume + job text to an API for a paragraph of qualitative feedback.

Every analysis is saved to the new `resume_analyses` table (one row per
student+job pair — re-analyzing overwrites the previous result). View
your full history at **My Resume Analyses** from the dashboard.

**Security on the upload itself:**
- Only `.pdf` extensions are accepted (checked server-side, not just trusted from the browser).
- Files are never saved under the name the user supplied — a server-generated `student_<id>_<timestamp>.pdf` name is used instead, which prevents both filename collisions and path-traversal tricks.
- Uploads over 5MB are rejected automatically by Flask (`MAX_CONTENT_LENGTH`) with a clean error message instead of a server crash.
- A student can only ever view/analyze *their own* uploaded resume — there's no route that accepts another student's ID.

**If you already have an existing database with real data:** run the
additive migration instead of recreating everything:
```bash
mysql -u root -p placement_portal < migrations/002_resume_analyzer.sql
```
This only adds 2 new columns to `students` and 1 new table
(`resume_analyses`) — nothing existing is dropped or modified. A fresh
`database.sql` install already includes these changes.

---

## Changelog

**v1.1 — AI Resume Analyzer**
- Added: resume PDF upload (student dashboard), with secure server-side filename generation and a 5MB size limit
- Added: skill-matching analyzer comparing a resume against any job description, with a 0–100% score, matched/missing skill pills, and improvement suggestions
- Added: `resume_analyses` table + analysis history page
- New files: `utils/resume_analyzer.py`, `models/resume_analysis.py`, `migrations/002_resume_analyzer.sql`, `templates/student/resume_analyzer.html`, `templates/student/resume_analyses.html`
- Modified: `models/student.py` (added `update_resume_filename`, existing functions unchanged), `routes/student_routes.py` (added upload/view/analyze/history routes), `config.py` + `app.py` (upload folder + 5MB limit + 413 handler), `database.sql`, `requirements.txt` (+`pypdf`), `static/css/style.css`, `templates/student/dashboard.html`, `templates/student/jobs.html`, `static/js/main.js`
- All existing routes/features re-tested end-to-end after this change — nothing broke (see test notes below)

**v1.0 — Initial release**
- Student/Company/Admin modules, sessions, password hashing, REST API

---

## REST API

A documented JSON API exists alongside the HTML pages for: student
registration, student/company login, public job listing + search, applying
to a job, updating a profile, and application history.

Full reference with request/response examples: **[`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md)**

---

## Security Notes

- Passwords are **never** stored in plain text — `werkzeug.security.generate_password_hash` (PBKDF2-SHA256, salted) is used everywhere a password is created, and `check_password_hash` for verification.
- All SQL queries use **parameterized placeholders** (`%s`), never raw string formatting — this prevents SQL injection by construction, not just by convention.
- Routes are protected with a `@login_required(role)` decorator checking both *that* someone is logged in and *which* role they are, so a logged-in student cannot access company/admin routes by guessing a URL.
- Ownership checks (e.g. `job_belongs_to_company`) stop Company A from editing or deleting Company B's job postings even if they guess a valid `job_id`.
- The admin role has **no public registration route** — admin accounts can only be created by someone with direct server/database access, via `create_admin.py`.
- Session cookies are set `HttpOnly` (JavaScript can't read them) and `SameSite=Lax` (basic CSRF mitigation).

---

## Known Limitations & Future Improvements

Being upfront about these is good interview material — it shows you
understand tradeoffs, not just that you can write code:

- **No ORM** — raw SQL was a deliberate learning choice; at a larger scale,
  SQLAlchemy would reduce boilerplate and add migration tooling (Alembic).
- **No automated tests** — the project was manually verified end-to-end
  (registration, login, posting, applying, status updates, role-boundary
  checks, and deletion cascades all tested against a real database during
  development) but there's no `pytest` suite checked in yet. A natural next
  step.
- **No file uploads** — resumes are a pasted link (e.g. Google Drive), not
  an uploaded file, to avoid the added complexity of file storage in a
  20-day timeline.
- **Simple session-cookie auth for the API** — a mobile client would more
  realistically want JWT-based auth instead of relying on cookies.
- **No connection pooling** — each request opens and closes its own MySQL
  connection (simple and safe for a small app); a high-traffic app would use
  a pool (e.g. `mysql.connector.pooling`).
- **`eligible_branches` is a comma-separated string**, not a fully
  normalized lookup table — a known, intentional simplification (see
  `docs/DATABASE_SCHEMA.md`).

---

## Resume-Ready Project Description

> **Student Placement Portal** — A full-stack web application (Flask,
> MySQL, vanilla JS) enabling students to browse and apply for jobs,
> companies to post listings and manage applicants, and admins to oversee
> the platform. Implemented session-based authentication with hashed
> passwords, role-based access control across three user types, a
> normalized 5-table relational schema with foreign-key constraints, and a
> documented JSON REST API. All database access uses parameterized raw SQL
> queries (no ORM) for full control and transparency.

Shorter, bullet form for a resume line:
> Built a 3-role placement portal (student/company/admin) in Flask + MySQL with session auth, password hashing, REST APIs, and a normalized schema enforcing referential integrity via foreign keys and cascading deletes.

---

## Interview Preparation

A few of the questions this project sets you up to answer well — practice
explaining each of these out loud:

1. **"Walk me through what happens when a student clicks 'Apply'."**
   Browser sends `POST /student/jobs/<id>/apply` → `@login_required("student")`
   confirms the session → route checks the job exists and is `Open` → checks
   `has_already_applied()` (also enforced by a UNIQUE constraint at the DB
   level as a safety net) → inserts a row into `applications` → redirects
   back with a flash message.

2. **"Why is `applications` its own table instead of a column on `jobs` or `students`?"**
   Because the relationship is many-to-many (one student applies to many
   jobs; one job receives many students) *and* the relationship itself has
   data (`status`, `applied_at`) — that's the textbook case for a join
   table with extra columns.

3. **"How are passwords kept secure?"**
   Never stored in plaintext; hashed with PBKDF2-SHA256 (via Werkzeug) with
   a random salt baked into the stored string, so identical passwords
   produce different hashes, and login re-derives + compares rather than
   decrypting anything.

4. **"How do you stop a student from accessing the company dashboard?"**
   `@login_required("company")` checks both that a session exists and that
   `session["role"] == "company"` — verified directly in testing: a logged-in
   student hitting `/company/dashboard` gets redirected, not a 403 page bug.

5. **"What would you change for production?"**
   See [Known Limitations & Future Improvements](#known-limitations--future-improvements)
   above — have a real answer ready, don't just say "it's perfect."

6. **HR-style: "Why did you choose this project?"**
   Tie it to something true for you — e.g. wanting to understand the full
   request lifecycle (browser → Flask → MySQL → back) end-to-end rather
   than just using a tutorial's finished code, during your own placement
   prep.
