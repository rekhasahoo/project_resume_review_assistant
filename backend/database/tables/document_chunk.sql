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