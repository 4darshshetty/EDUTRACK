from fastapi import APIRouter, Depends

from app.core.dependencies import require_role
from app.models.user import User, UserRole

router = APIRouter(prefix="/student", tags=["Student"])

@router.get("/dashboard")
async def student_dashboard(
    student: User = Depends(require_role(UserRole.STUDENT))
):
    return {
        "success": True,
        "message": "Student access authorized",
        "student": student.full_name,
        "usn": student.usn,
        "department": student.department
    }
