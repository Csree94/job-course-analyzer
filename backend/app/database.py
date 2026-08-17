"""
Database setup for the Job & Course Skill Analyzer.

Uses SQLite through SQLAlchemy. The database file (job_course_analyzer.db)
is created automatically in the backend folder the first time the app runs.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# The database lives next to the backend folder (backend/job_course_analyzer.db).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.getenv(
    "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'job_course_analyzer.db')}"
)

# check_same_thread=False is required because FastAPI can use multiple threads
# while SQLite only allows one thread per connection by default.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All models inherit from this base class.
Base = declarative_base()


def get_db():
    """FastAPI dependency that provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
