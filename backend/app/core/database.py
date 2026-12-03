from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# Handle SQLite vs PostgreSQL thread safety
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def ensure_sqlite_migrations():
    """Idempotently add new columns to existing SQLite tables without losing data."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        return
    new_cols = [
        ("complaints", "audit_viz_url", "VARCHAR(500)"),
        ("complaints", "background_match_score", "FLOAT"),
        ("complaints", "defect_cleared_score", "FLOAT"),
        ("complaints", "audit_tier", "INTEGER"),
        ("complaints", "audit_status", "VARCHAR(50)"),
    ]
    with engine.begin() as conn:
        for table, col, col_type in new_cols:
            existing = [row[1] for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()]
            if col not in existing:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}"))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
