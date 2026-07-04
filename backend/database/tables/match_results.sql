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
