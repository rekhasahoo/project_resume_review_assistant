"""
Run this once to create all tables:
    python -m database.init_db
"""
from database.connection import engine
from database.base import Base
from sqlalchemy import text

# Import all models so they register with Base.metadata before create_all is called
from database.models.user import User
from database.models.job import Job
from database.models.job_description import JobDescription
from database.models.resume import Resume
from database.models.match_result import MatchResult
from database.models.document_chunk import DocumentChunk


def _ensure_rag_columns():
    if not engine.url.drivername.startswith("sqlite"):
        return

    with engine.connect() as conn:
        cols = conn.execute(text("PRAGMA table_info(match_results)")).fetchall()
        col_names = [c[1] for c in cols]
        json_columns = ["skill_gap_feedback", "evidence", "retrieval_metadata"]
        for column_name in json_columns:
            if column_name not in col_names:
                conn.execute(text(f"ALTER TABLE match_results ADD COLUMN {column_name} JSON"))
        if "experience_fit" not in col_names:
            conn.execute(text("ALTER TABLE match_results ADD COLUMN experience_fit VARCHAR"))
        conn.commit()


def init_db():
    Base.metadata.create_all(bind=engine)
    _ensure_rag_columns()
    print("Database tables created successfully.")


if __name__ == "__main__":
    init_db()
