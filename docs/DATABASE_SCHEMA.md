# Database Schema — Student Placement Portal

Database engine: **MySQL 8 / MariaDB 10+**, InnoDB storage engine (required for foreign keys).
Full creation script: [`database.sql`](../database.sql).

## Entity-Relationship Overview

```
 students                companies
+------------+          +-------------+
| student_id |◄───┐     | company_id  |◄───┐
| full_name  |    │     | company_name|    │
| email      |    │     | email       |    │
| ...        |    │     | ...         |    │
+------------+    │     +-------------+    │
      ▲           │            ▲           │
      │ 1          │ many       │ 1          │ many
      │            │            │            │
      │      applications       │          jobs
      │      +---------------+  │     +--------------+
      └──────│ student_id FK │  │     │ job_id        │
             │ job_id     FK │──┼────▶│ company_id FK │◄──┘
             │ status        │  │     │ title         │
             │ applied_at    │  │     │ ...           │
             +---------------+  │     +--------------+
                                 │
                              admins
                         +----------------+
                         | admin_id       |   (standalone — no FK
                         | username       |    relationships; admins
                         | password_hash  |    manage everything else)
                         +----------------+
```

**In words:**
- One **company** posts many **jobs** (1 → many).
- One **student** submits many **applications** (1 → many).
- One **job** receives many **applications** (1 → many).
- `applications` is therefore a classic **many-to-many join table**
  between `students` and `jobs`, with extra columns (`status`,
  `applied_at`) describing *that specific relationship* — this is why
  it isn't modelled as a simple bridging table with only two foreign
  keys.
- `admins` has no foreign key relationships to the other tables; admins
  read and manage all of them directly via application logic, not via
  DB-level relationships.

---

## Tables

### `students`
| Column | Type | Notes |
|---|---|---|
| student_id | INT, PK, AUTO_INCREMENT | |
| full_name | VARCHAR(100) | |
| email | VARCHAR(150), UNIQUE | login identifier |
| password_hash | VARCHAR(255) | never store plaintext — see "Password Hashing" below |
| phone | VARCHAR(15) | optional |
| branch | VARCHAR(100) | e.g. "Computer Science" |
| cgpa | DECIMAL(4,2) | 0.00–10.00 |
| graduation_year | INT | |
| resume_link | VARCHAR(255) | external link (Google Drive, etc.) |
| created_at | TIMESTAMP | defaults to `CURRENT_TIMESTAMP` |

### `companies`
| Column | Type | Notes |
|---|---|---|
| company_id | INT, PK, AUTO_INCREMENT | |
| company_name | VARCHAR(150) | |
| email | VARCHAR(150), UNIQUE | login identifier |
| password_hash | VARCHAR(255) | |
| website | VARCHAR(255) | optional |
| description | TEXT | optional |
| created_at | TIMESTAMP | |

### `admins`
| Column | Type | Notes |
|---|---|---|
| admin_id | INT, PK, AUTO_INCREMENT | |
| username | VARCHAR(100), UNIQUE | |
| password_hash | VARCHAR(255) | |
| email | VARCHAR(150) | optional, informational only |

No public registration route exists for this table — accounts are
created with `python create_admin.py` (run on the server directly).

### `jobs`
| Column | Type | Notes |
|---|---|---|
| job_id | INT, PK, AUTO_INCREMENT | |
| company_id | INT, **FK → companies.company_id**, `ON DELETE CASCADE` | deleting a company deletes its jobs |
| title | VARCHAR(150) | |
| description | TEXT | |
| location | VARCHAR(100) | optional |
| job_type | ENUM('Full-Time','Internship','Part-Time') | default `Full-Time` |
| salary | VARCHAR(50) | free text (e.g. "₹8 LPA") rather than a strict number, since stipends/ranges don't fit a single numeric column cleanly |
| min_cgpa | DECIMAL(4,2) | eligibility filter |
| eligible_branches | VARCHAR(255) | comma-separated, or `"All"` |
| status | ENUM('Open','Closed') | default `Open` |
| posted_at | TIMESTAMP | |

### `applications`
| Column | Type | Notes |
|---|---|---|
| application_id | INT, PK, AUTO_INCREMENT | |
| student_id | INT, **FK → students.student_id**, `ON DELETE CASCADE` | |
| job_id | INT, **FK → jobs.job_id**, `ON DELETE CASCADE` | |
| status | ENUM('Pending','Shortlisted','Rejected','Selected') | default `Pending` |
| applied_at | TIMESTAMP | |
| | **UNIQUE(student_id, job_id)** | a student cannot apply to the same job twice — enforced by the database itself, not just application code, so it holds even under concurrent requests |

---

## Why `ON DELETE CASCADE`?

If a company account is removed, its job postings (and every
application to those jobs) become meaningless orphaned rows. `CASCADE`
tells MySQL to automatically delete those dependent rows for us,
keeping the database consistent without extra application code. This
is why the Admin "Remove company/student/job" actions are single
queries — the database handles the ripple effect.

## Password hashing

No password is ever stored in plain text. `password_hash` columns store
the output of Werkzeug's `generate_password_hash()` (PBKDF2-SHA256 by
default, with a random salt baked into the string and a configurable
iteration count). Login calls `check_password_hash(stored_hash, attempt)`,
which re-derives the hash from the attempt using the same salt/iterations
embedded in the stored string and compares — the plaintext password is
never compared directly, and two identical passwords from different
users will still produce different hashes because of the random salt.

## Indexes

Besides the automatic indexes MySQL creates for primary and foreign
keys, two extra indexes speed up common lookups:
```sql
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_applications_status ON applications(status);
```
These matter because "show all **open** jobs" and "count applications
by **status**" are two of the most frequent queries in the whole app
(student job feed, admin dashboard statistics).

## Possible future normalization improvements

- `eligible_branches` is a comma-separated string rather than its own
  table (`job_branches`), which is a deliberate simplification — a
  fully normalized version would have a `branches` lookup table and a
  `job_branches` many-to-many join table. Worth mentioning in an
  interview as a known tradeoff if asked "is this schema fully
  normalized?"
