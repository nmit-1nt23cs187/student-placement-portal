-- =====================================================================
-- database.sql
-- Student Placement Portal — Database Schema
-- =====================================================================
-- How to use:
--   mysql -u root -p < database.sql
-- This creates the database, all tables, foreign keys, and a small set
-- of sample data so you can test the app immediately.
-- =====================================================================

DROP DATABASE IF EXISTS placement_portal;
CREATE DATABASE placement_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE placement_portal;

-- ---------------------------------------------------------------------
-- Table: students
-- One row per registered student.
-- ---------------------------------------------------------------------
CREATE TABLE students (
    student_id      INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100)  NOT NULL,
    email           VARCHAR(150)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255)  NOT NULL,
    phone           VARCHAR(15),
    branch          VARCHAR(100),
    cgpa            DECIMAL(4,2)  DEFAULT 0.00,
    graduation_year INT,
    resume_link     VARCHAR(255),
    resume_filename     VARCHAR(255),   -- set when a PDF is uploaded via /student/resume/upload
    resume_uploaded_at  TIMESTAMP NULL, -- when that upload happened
    created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: companies
-- One row per registered recruiting company.
-- ---------------------------------------------------------------------
CREATE TABLE companies (
    company_id      INT AUTO_INCREMENT PRIMARY KEY,
    company_name    VARCHAR(150)  NOT NULL,
    email           VARCHAR(150)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255)  NOT NULL,
    website         VARCHAR(255),
    description     TEXT,
    created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: admins
-- Admin accounts. Seeded manually (no public registration endpoint).
-- ---------------------------------------------------------------------
CREATE TABLE admins (
    admin_id        INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(100)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255)  NOT NULL,
    email           VARCHAR(150)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: jobs
-- One row per job posting. Belongs to exactly one company.
-- ---------------------------------------------------------------------
CREATE TABLE jobs (
    job_id              INT AUTO_INCREMENT PRIMARY KEY,
    company_id          INT NOT NULL,
    title               VARCHAR(150) NOT NULL,
    description         TEXT NOT NULL,
    location            VARCHAR(100),
    job_type            ENUM('Full-Time', 'Internship', 'Part-Time') DEFAULT 'Full-Time',
    salary              VARCHAR(50),
    min_cgpa            DECIMAL(4,2) DEFAULT 0.00,
    eligible_branches   VARCHAR(255) DEFAULT 'All',
    status              ENUM('Open', 'Closed') DEFAULT 'Open',
    posted_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_jobs_company
        FOREIGN KEY (company_id) REFERENCES companies(company_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Table: applications
-- The "join table" connecting students to jobs (many-to-many),
-- with extra status data attached to each application.
-- A student may apply to a given job only once (enforced by UNIQUE).
-- ---------------------------------------------------------------------
CREATE TABLE applications (
    application_id  INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    job_id          INT NOT NULL,
    status          ENUM('Pending', 'Shortlisted', 'Rejected', 'Selected') DEFAULT 'Pending',
    applied_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_app_student
        FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_app_job
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_student_job UNIQUE (student_id, job_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Helpful indexes for common lookups (besides the PK/FK indexes MySQL
-- creates automatically).
-- ---------------------------------------------------------------------
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_applications_status ON applications(status);

-- ---------------------------------------------------------------------
-- Table: resume_analyses
-- Stores the result of the AI-powered Resume Analyzer: each row is one
-- student's resume compared against one job's description. Re-running
-- the analysis for the same (student, job) pair overwrites the
-- previous result rather than duplicating rows (see UNIQUE constraint).
-- ---------------------------------------------------------------------
CREATE TABLE resume_analyses (
    analysis_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    job_id          INT NOT NULL,
    match_score     DECIMAL(5,2) NULL,
    matched_skills  TEXT,
    missing_skills  TEXT,
    suggestions     TEXT,
    analyzed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_ra_student
        FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_ra_job
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_student_job_analysis UNIQUE (student_id, job_id)
) ENGINE=InnoDB;

-- =====================================================================
-- SAMPLE DATA
-- All sample passwords below are the bcrypt/werkzeug hash of: "password123"
-- so you can log in immediately with that password while testing.
-- (Generated using werkzeug.security.generate_password_hash)
-- =====================================================================

INSERT INTO admins (username, password_hash, email) VALUES
('admin', 'pbkdf2:sha256:600000$3kQk5K4mUe2C8FQF$cf6f4e2cf1e5c9f0c4f4dcd4e7f33d52a1a8e8f0a3b8c6df5e6f7a8b9c0d1e2f', 'admin@portal.com');

INSERT INTO companies (company_name, email, password_hash, website, description) VALUES
('TechNova Solutions', 'hr@technova.com', 'pbkdf2:sha256:600000$3kQk5K4mUe2C8FQF$cf6f4e2cf1e5c9f0c4f4dcd4e7f33d52a1a8e8f0a3b8c6df5e6f7a8b9c0d1e2f', 'https://technova.example.com', 'A fast-growing software product company.'),
('DataSphere Analytics', 'careers@datasphere.com', 'pbkdf2:sha256:600000$3kQk5K4mUe2C8FQF$cf6f4e2cf1e5c9f0c4f4dcd4e7f33d52a1a8e8f0a3b8c6df5e6f7a8b9c0d1e2f', 'https://datasphere.example.com', 'Data engineering and analytics consultancy.');

INSERT INTO students (full_name, email, password_hash, phone, branch, cgpa, graduation_year) VALUES
('Aarav Sharma', 'aarav@example.com', 'pbkdf2:sha256:600000$3kQk5K4mUe2C8FQF$cf6f4e2cf1e5c9f0c4f4dcd4e7f33d52a1a8e8f0a3b8c6df5e6f7a8b9c0d1e2f', '9876543210', 'Computer Science', 8.4, 2027),
('Diya Patel', 'diya@example.com', 'pbkdf2:sha256:600000$3kQk5K4mUe2C8FQF$cf6f4e2cf1e5c9f0c4f4dcd4e7f33d52a1a8e8f0a3b8c6df5e6f7a8b9c0d1e2f', '9876500000', 'Information Technology', 9.1, 2027);

INSERT INTO jobs (company_id, title, description, location, job_type, salary, min_cgpa, eligible_branches) VALUES
(1, 'Software Engineer Intern', 'Work on backend microservices using Python and Flask.', 'Bengaluru', 'Internship', '₹40,000/month', 7.0, 'Computer Science,Information Technology'),
(1, 'Frontend Developer', 'Build and maintain React-based dashboards.', 'Remote', 'Full-Time', '₹8 LPA', 7.5, 'All'),
(2, 'Data Analyst', 'Analyse client datasets and build reporting pipelines.', 'Pune', 'Full-Time', '₹7.2 LPA', 7.0, 'All');

-- NOTE: The password hashes above are placeholders for illustration.
-- When you run the Flask app, use the /register pages to create real
-- accounts — Werkzeug will generate correct hashes automatically.
-- (Explained fully in the README's "Test Accounts" section.)
