
from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import UserResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.get("/me", response_model=UserResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return UserResponse(
        id=str(current_user.id),
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role.value,
        status=current_user.status.value,
        usn=current_user.usn,
        department=current_user.department,
        branch=current_user.branch,
        scheme_year=current_user.scheme_year,
        current_semester=current_user.current_semester,
        entry_type=current_user.entry_type,
    )
