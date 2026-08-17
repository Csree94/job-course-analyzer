"""
Pydantic schemas used for request validation and response formatting.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# ---------- Authentication ----------

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    confirm_password: str

    @field_validator("confirm_password")
    @classmethod
    def passwords_must_match(cls, value, info):
        password = info.data.get("password")
        if password is not None and value != password:
            raise ValueError("Passwords do not match")
        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    subscription_status: str
    analysis_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class Message(BaseModel):
    message: str


# ---------- Analysis ----------

class AnalysisRequest(BaseModel):
    query: str

    @field_validator("query")
    @classmethod
    def query_must_not_be_empty(cls, value):
        if not value.strip():
            raise ValueError("Please enter a job title, job description, course name, or question.")
        return value.strip()


class AnalysisOut(BaseModel):
    id: int
    query: str
    result: str
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisResult(AnalysisOut):
    """Returned after a successful analysis, with the updated usage counts."""
    analysis_count: int
    analyses_remaining: Optional[int]  # None means unlimited (SUBSCRIBED)


# ---------- Subscription ----------

class SubscriptionStatus(BaseModel):
    subscription_status: str  # FREE | SUBSCRIBED
    analysis_count: int
    free_limit: int = 3
    analyses_remaining: Optional[int]  # None means unlimited (SUBSCRIBED)
