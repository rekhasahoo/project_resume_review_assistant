"""
One-time migration for local SQLite databases created before RAG support.

Run from backend/:
    python -m database.migrate_add_rag
"""
from sqlalchemy import text

from database.connection import engine


def _column_names(conn, table_name: str) -> list[str]:
    rows = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
    return [row[1] for row in rows]


def migrate():
    with engine.connect() as conn:
        conn.execute(text("""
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
            )
        """))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_document_chunks_jd_id ON document_chunks (jd_id)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_document_chunks_resume_id ON document_chunks (resume_id)"))

        match_columns = _column_names(conn, "match_results")
        for column_name in ["skill_gap_feedback", "evidence", "retrieval_metadata"]:
            if column_name not in match_columns:
                conn.execute(text(f"ALTER TABLE match_results ADD COLUMN {column_name} JSON"))
        if "experience_fit" not in match_columns:
            conn.execute(text("ALTER TABLE match_results ADD COLUMN experience_fit VARCHAR"))

        conn.commit()
        print("RAG migration complete.")


if __name__ == "__main__":
    migrate()