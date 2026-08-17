"""
Analysis routes: run an AI analysis (via OpenRouter) and view history.

The 3-free-analysis limit is enforced HERE on the backend. The frontend
cannot bypass it by simply hiding the button.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, models, openrouter, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter()

FREE_ANALYSIS_LIMIT = 3


def _remaining_for(user: models.User):
    """How many analyses the user has left (None = unlimited)."""
    if user.subscription_status == "SUBSCRIBED":
        return None
    return max(0, FREE_ANALYSIS_LIMIT - user.analysis_count)


def _check_analysis_allowed(user: models.User) -> None:
    if user.subscription_status != "SUBSCRIBED" and user.analysis_count >= FREE_ANALYSIS_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have used all 3 free analyses. Please subscribe to continue.",
        )


@router.post("", response_model=schemas.AnalysisResult)
def analyze(
    data: schemas.AnalysisRequest,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze a job/course query with the AI and save it to history."""
    # 1. Enforce the free limit (SUBSCRIBED users are unlimited).
    _check_analysis_allowed(user)

    # 2. Ask the AI. On failure nothing is saved and no analysis is counted.
    try:
        result = openrouter.analyze(data.query)
    except openrouter.OpenRouterError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {exc}",
        )

    # 3. Save the successful analysis and increase the counter.
    analysis = crud.create_analysis(db, user, data.query, result)
    crud.increment_analysis_count(db, user)

    return schemas.AnalysisResult(
        id=analysis.id,
        query=analysis.query,
        result=analysis.result,
        created_at=analysis.created_at,
        analysis_count=user.analysis_count,
        analyses_remaining=_remaining_for(user),
    )


@router.get("/history", response_model=list[schemas.AnalysisOut])
def analysis_history(
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return only the authenticated user's previous analyses (newest first)."""
    return crud.get_analysis_history(db, user)
