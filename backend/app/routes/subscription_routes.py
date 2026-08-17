"""
Subscription routes (demonstration only — no real payments).

POST /subscription/subscribe flips a FREE user to SUBSCRIBED so they get
unlimited analyses. The logic is isolated here so a real payment gateway
(e.g. Stripe) could be wired in later without touching other routes.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter()

FREE_ANALYSIS_LIMIT = 3


@router.get("/status", response_model=schemas.SubscriptionStatus)
def subscription_status(user: models.User = Depends(get_current_user)):
    """Return the user's subscription status and analysis usage."""
    if user.subscription_status == "SUBSCRIBED":
        remaining = None  # unlimited
    else:
        remaining = max(0, FREE_ANALYSIS_LIMIT - user.analysis_count)
    return schemas.SubscriptionStatus(
        subscription_status=user.subscription_status,
        analysis_count=user.analysis_count,
        analyses_remaining=remaining,
    )


@router.post("/subscribe", response_model=schemas.UserOut)
def subscribe(
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Simulate subscribing: FREE -> SUBSCRIBED (unlimited analyses)."""
    if user.subscription_status == "SUBSCRIBED":
        return user
    return crud.subscribe_user(db, user)
