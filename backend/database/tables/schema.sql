-- Run this file to create the full schema in one shot:
--   sqlite3 database/resume_review.db < database/tables/schema.sql
--
-- Order matters because of foreign key dependencies:
-- users -> jobs -> job_descriptions -> resumes -> match_results

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR NOT NULL,
    email VARCHAR NOT NULL UNIQUE,
    hashed_password VARCHAR NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR NOT NULL,
    department VARCHAR,
    location VARCHAR,
    status VARCHAR DEFAULT 'open',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
CREATE INDEX IF NOT EXISTS ix_jobs_user_id ON jobs (user_id);

CREATE TABLE IF NOT EXISTS job_descriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL UNIQUE,
    raw_text TEXT NOT NULL,
    extracted_data JSON,
    file_path TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs (id)
);
CREATE INDEX IF NOT EXISTS ix_job_descriptions_job_id ON job_descriptions (job_id);

CREATE TABLE IF NOT EXISTS resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jd_id INTEGER NOT NULL,
    candidate_name VARCHAR,
    candidate_email VARCHAR,
    raw_text TEXT NOT NULL,
    extracted_data JSON,
    file_path TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
);
CREATE INDEX IF NOT EXISTS ix_resumes_jd_id ON resumes (jd_id);

CREATE TABLE IF NOT EXISTS match_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id INTEGER NOT NULL UNIQUE,
    jd_id INTEGER NOT NULL,
    match_score FLOAT NOT NULL,
    recommendation VARCHAR NOT NULL,
    summary TEXT,
    matched_skills JSON,
    missing_skills JSON,
    skill_gap_feedback JSON,
    evidence JSON,
    retrieval_metadata JSON,
    experience_fit VARCHAR,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
);
CREATE INDEX IF NOT EXISTS ix_match_results_resume_id ON match_results (resume_id);
CREATE INDEX IF NOT EXISTS ix_match_results_jd_id ON match_results (jd_id);

CREATE TABLE IF NOT EXISTS document_chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_type VARCHAR NOT NULL,
    job_id INTEGER,
    jd_id INTEGER,
    resume_id INTEGER,
    chunk_index INTEGER NOT NULL,
    page_number INTEGER,
    section VARCHAR,
    content TEXT NOT NULL,
    token_count INTEGER,
    extraction_source VARCHAR,
    embedding JSON,
    embedding_model VARCHAR,
    vector_store_id VARCHAR,
    embedded_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (resume_id) REFERENCES resumes (id)
);
CREATE INDEX IF NOT EXISTS ix_document_chunks_jd_id ON document_chunks (jd_id);
CREATE INDEX IF NOT EXISTS ix_document_chunks_resume_id ON document_chunks (resume_id);
