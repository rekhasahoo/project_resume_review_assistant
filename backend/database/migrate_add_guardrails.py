"""
Run this once to add the resume/JD guardrail columns to an existing database:
    python -m database.migrate_add_guardrails
"""
from database.connection import engine
from sqlalchemy import text


def _ensure_guardrail_columns():
    if not engine.url.drivername.startswith("sqlite"):
        return

    with engine.connect() as conn:
        cols = conn.execute(text("PRAGMA table_info(match_results)")).fetchall()
        col_names = [c[1] for c in cols]
        if "action" not in col_names:
            conn.execute(text("ALTER TABLE match_results ADD COLUMN action VARCHAR"))
        if "resume_guardrail" not in col_names:
            conn.execute(text("ALTER TABLE match_results ADD COLUMN resume_guardrail JSON"))
        conn.commit()


if __name__ == "__main__":
    _ensure_guardrail_columns()
    print("match_results guardrail columns are up to date.")
