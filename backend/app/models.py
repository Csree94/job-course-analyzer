"""
Database models.

- User:    one user -> many analyses
- Analysis: belongs to exactly one user
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def utcnow():
    """Naive UTC timestamp (stored in SQLite as UTC)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)  # never store plain text
    subscription_status = Column(String(20), default="FREE")  # FREE | SUBSCRIBED
    analysis_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)

    # One user has many analyses. If the user is deleted, their analyses go too.
    analyses = relationship(
        "Analysis", back_populates="user", cascade="all, delete-orphan"
    )


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    query = Column(Text, nullable=False)
    result = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="analyses")
