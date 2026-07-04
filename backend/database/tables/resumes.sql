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
