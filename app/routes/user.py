from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.models.user import User

from app.dependencies.auth import (
    get_current_user
)

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# SEARCH USERS
@router.get("/search")
async def search_users(
    keyword: str = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    users = db.query(User).filter(
        User.email.ilike(f"%{keyword}%")
    ).all()

    return users