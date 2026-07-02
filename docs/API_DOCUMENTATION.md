# API Documentation — Student Placement Portal

All endpoints below live under the `/api` prefix and return **JSON**.
They are separate from the server-rendered HTML pages (e.g. `/student/dashboard`),
which exist for normal browser navigation.

Every response follows the same shape, so any client (mobile app, frontend
JS, Postman, etc.) can parse it predictably:

```json
{
  "success": true,
  "message": "Human-readable description of what happened.",
  "data": { }
}
```

`data` is omitted or `null` on error responses.

Authenticated endpoints rely on the Flask **session cookie** set by the
`/api/login/...` endpoints — call login first, then reuse the same
`requests.Session()` (Python) or keep cookies enabled (Postman/browser)
for subsequent calls.

---

## 1. Register a Student

`POST /api/register/student`

**Request body**
```json
{
  "full_name": "Aarav Sharma",
  "email": "aarav@example.com",
  "password": "Password123",
  "branch": "Computer Science",
  "cgpa": 8.4,
  "phone": "9876543210",
  "graduation_year": 2027
}
```

| Field | Required | Notes |
|---|---|---|
| full_name | yes | |
| email | yes | must be a valid email format, must be unused |
| password | yes | minimum 6 characters |
| branch | yes | |
| cgpa | yes | number, 0–10 |
| phone | no | 10-digit Indian mobile format if provided |
| graduation_year | no | |

**Success — `201 Created`**
```json
{ "success": true, "message": "Student registered.", "data": { "student_id": 7 } }
```

**Errors**
- `400` — a required field is missing, or email/password/CGPA fails validation
- `409` — email already registered

---

## 2. Student Login

`POST /api/login/student`

**Request body**
```json
{ "email": "aarav@example.com", "password": "Password123" }
```

**Success — `200 OK`** — returns the student record (password hash excluded) and starts a session.
```json
{
  "success": true,
  "message": "Login successful.",
  "data": { "student_id": 7, "full_name": "Aarav Sharma", "email": "aarav@example.com", "...": "..." }
}
```

**Errors**
- `401` — invalid email or password

---

## 3. Company Login

`POST /api/login/company`

**Request body**
```json
{ "email": "hr@technova.com", "password": "Password123" }
```

Same shape and status codes as student login, but starts a `company` session and returns the company record.

> Companies register through the HTML form at `/company/register` — there is currently no separate JSON registration endpoint for companies, since the JSON API was scoped to the flows that benefit most from a programmatic client (student-facing actions, the public job feed).

---

## 4. List / Search Open Jobs

`GET /api/jobs?q=<keyword>`

Public endpoint — **no login required**, like any public job board listing.

| Query param | Required | Notes |
|---|---|---|
| q | no | Filters by job title, location, or company name (case-insensitive, partial match) |

**Success — `200 OK`**
```json
{
  "success": true,
  "message": "3 job(s) found.",
  "data": [
    {
      "job_id": 1, "title": "Software Engineer Intern", "company_name": "TechNova Solutions",
      "location": "Bengaluru", "job_type": "Internship", "salary": "₹40,000/month",
      "min_cgpa": 7.0, "eligible_branches": "Computer Science,Information Technology",
      "status": "Open", "posted_at": "Sun, 28 Jun 2026 08:00:00 GMT"
    }
  ]
}
```

---

## 5. Apply for a Job

`POST /api/jobs/<job_id>/apply`

**Requires:** an active **student** session (login first).

**Success — `201 Created`**
```json
{ "success": true, "message": "Application submitted.", "data": { "application_id": 12 } }
```

**Errors**
- `401` — not logged in / not a student
- `404` — job does not exist or is closed
- `409` — already applied to this job (enforced by a UNIQUE constraint on `(student_id, job_id)` at the database level, not just application logic)

---

## 6. Update Student Profile

`PUT /api/profile`

**Requires:** an active **student** session.

**Request body** — only include fields you want to change; omitted fields keep their current value.
```json
{ "phone": "9999999999", "resume_link": "https://drive.google.com/..." }
```

**Success — `200 OK`**
```json
{ "success": true, "message": "Profile updated." }
```

---

## 7. Application History

`GET /api/applications`

**Requires:** an active **student** session.

**Success — `200 OK`**
```json
{
  "success": true,
  "message": "1 application(s).",
  "data": [
    {
      "application_id": 12, "job_id": 1, "title": "Software Engineer Intern",
      "company_name": "TechNova Solutions", "status": "Pending",
      "applied_at": "Sun, 28 Jun 2026 08:00:08 GMT"
    }
  ]
}
```

---

## Status codes used across the API

| Code | Meaning |
|---|---|
| 200 | Success (read or update) |
| 201 | Success (a new resource was created) |
| 400 | Bad request — validation failed |
| 401 | Not authenticated, or wrong role for this endpoint |
| 404 | Resource not found |
| 409 | Conflict (duplicate email, duplicate application) |
| 500 | Unexpected server error (e.g. database unreachable) |

## A note on security

These endpoints intentionally reuse the same session-cookie auth as the
HTML pages rather than issuing separate API tokens — this keeps the
project's auth model in one place and is explainable in an interview as
a deliberate scope decision. A production system serving a separate
mobile app would more likely issue **JWTs** or API keys instead of
relying on cookies; that tradeoff is documented in the README's "Future
Improvements" section.
