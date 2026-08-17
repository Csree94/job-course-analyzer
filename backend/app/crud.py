"""
CRUD helpers: small functions that talk to the database.
Keeping these separate from the routes keeps the routes short and readable.
"""

from sqlalchemy.orm import Session

from . import auth, models, schemas


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    """Create a new FREE user with 0 analyses. Passwords are hashed, never stored raw."""
    user = models.User(
        name=data.name.strip(),
        email=data.email.lower().strip(),
        password_hash=auth.hash_password(data.password),
        subscription_status="FREE",
        analysis_count=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def increment_analysis_count(db: Session, user: models.User) -> None:
    user.analysis_count += 1
    db.commit()
    db.refresh(user)


def create_analysis(
    db: Session, user: models.User, query: str, result: str
) -> models.Analysis:
    analysis = models.Analysis(user_id=user.id, query=query, result=result)
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def get_analysis_history(db: Session, user: models.User, limit: int = 50):
    """The authenticated user's analyses, newest first."""
    return (
        db.query(models.Analysis)
        .filter(models.Analysis.user_id == user.id)
        .order_by(models.Analysis.created_at.desc(), models.Analysis.id.desc())
        .limit(limit)
        .all()
    )


def subscribe_user(db: Session, user: models.User) -> models.User:
    """Simulated subscription: switch the user to SUBSCRIBED (unlimited analyses)."""
    user.subscription_status = "SUBSCRIBED"
    db.commit()
    db.refresh(user)
    return user
