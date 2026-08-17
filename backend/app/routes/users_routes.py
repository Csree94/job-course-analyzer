"""
User routes: information about the currently authenticated user.
"""

from fastapi import APIRouter, Depends

from .. import models, schemas
from ..dependencies import get_current_user

router = APIRouter()


@router.get("/me", response_model=schemas.UserOut)
def get_me(user: models.User = Depends(get_current_user)):
    """Return the currently authenticated user's information."""
    return user
