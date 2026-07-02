-- =====================================================================
-- Migration 002: Resume Analyzer feature
-- =====================================================================
-- Run this ONLY if your database was created from an earlier version
-- of database.sql (i.e. you already have data you want to keep).
--
-- Usage:
--   mysql -u root -p placement_portal < migrations/002_resume_analyzer.sql
--
-- This is purely ADDITIVE: it adds 2 new columns and 1 new table.
-- Nothing is dropped, nothing existing is modified or deleted.
-- If you're setting up the database for the FIRST time, you don't need
-- this file — the main database.sql already includes these changes.
-- =====================================================================

USE placement_portal;

-- ---------------------------------------------------------------------
-- 1. Let students store an uploaded resume PDF (separate from the
--    existing `resume_link` column, which stays untouched for anyone
--    who prefers pasting a Google Drive link instead of uploading).
-- ---------------------------------------------------------------------
ALTER TABLE students
    ADD COLUMN resume_filename VARCHAR(255) NULL AFTER resume_link;

ALTER TABLE students
    ADD COLUMN resume_uploaded_at TIMESTAMP NULL AFTER resume_filename;

-- ---------------------------------------------------------------------
-- 2. Store each resume-vs-job analysis result.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS resume_analyses (
    analysis_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    job_id          INT NOT NULL,
    match_score     DECIMAL(5,2) NULL,   -- NULL if the job listed no recognizable skills
    matched_skills  TEXT,                 -- comma-separated, e.g. "flask,mysql,python"
    missing_skills  TEXT,
    suggestions     TEXT,                 -- " | "-separated improvement tips
    analyzed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_ra_student
        FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_ra_job
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
        ON DELETE CASCADE,

    -- Re-analyzing the same job overwrites the previous result instead
    -- of piling up duplicate rows (see models/resume_analysis.py).
    CONSTRAINT uq_student_job_analysis UNIQUE (student_id, job_id)
) ENGINE=InnoDB;
