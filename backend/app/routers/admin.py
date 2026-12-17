import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from beanie import PydanticObjectId

from app.core.dependencies import require_role
from app.models.user import User, UserRole, UserStatus

router = APIRouter(prefix="/admin", tags=["Admin"])


class StudentStatusUpdate(BaseModel):
    status: UserStatus


def student_data(student: User):
    return {
        "id": str(student.id),
        "full_name": student.full_name,
        "email": str(student.email),
        "usn": student.usn,
        "department": student.department,
        "status": student.status.value,
        "created_at": student.created_at
    }


@router.get("/dashboard")
async def admin_dashboard(
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    total = await User.find(
        User.role == UserRole.STUDENT
    ).count()

    active = await User.find(
        User.role == UserRole.STUDENT,
        User.status == UserStatus.ACTIVE
    ).count()

    inactive = await User.find(
        User.role == UserRole.STUDENT,
        User.status == UserStatus.INACTIVE
    ).count()

    suspended = await User.find(
        User.role == UserRole.STUDENT,
        User.status == UserStatus.SUSPENDED
    ).count()

    return {
        "success": True,
        "admin": current_user.full_name,
        "statistics": {
            "total_students": total,
            "active_students": active,
            "inactive_students": inactive,
            "suspended_students": suspended
        }
    }


@router.get("/students")
async def get_students(
    search: str = Query(default="", max_length=100),
    status: UserStatus | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    query = {"role": UserRole.STUDENT.value}

    if status:
        query["status"] = status.value

    if search.strip():
        pattern = re.escape(search.strip())
        query["$or"] = [
            {"full_name": {"$regex": pattern, "$options": "i"}},
            {"email": {"$regex": pattern, "$options": "i"}},
            {"usn": {"$regex": pattern, "$options": "i"}},
            {"department": {"$regex": pattern, "$options": "i"}}
        ]

    total = await User.find(query).count()

    students = await (
        User.find(query)
        .sort("-created_at")
        .skip((page - 1) * page_size)
        .limit(page_size)
        .to_list()
    )

    return {
        "success": True,
        "students": [student_data(s) for s in students],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.patch("/students/{student_id}/status")
async def update_student_status(
    student_id: str,
    payload: StudentStatusUpdate,
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    try:
        object_id = PydanticObjectId(student_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid student ID")

    student = await User.get(object_id)

    if not student or student.role != UserRole.STUDENT:
        raise HTTPException(status_code=404, detail="Student not found")

    student.status = payload.status
    student.updated_at = datetime.now(timezone.utc)
    await student.save()

    return {
        "success": True,
        "message": "Student account status updated",
        "student": student_data(student)
    }

# ============================================================
# COLLEGE ROSTER MANAGEMENT
# ============================================================

from app.models.student_roster import StudentRoster


@router.get("/roster/dashboard")
async def get_roster_dashboard(
    current_admin: User = Depends(require_role(UserRole.ADMIN))
):
    roster_students = await StudentRoster.find_all().to_list()
    registered_users = await User.find(
        User.role == UserRole.STUDENT
    ).to_list()

    roster_usns = {student.usn for student in roster_students}

    registered_usns = {
        user.usn
        for user in registered_users
        if user.usn and user.usn in roster_usns
    }

    total = len(roster_students)
    registered = len(registered_usns)

    return {
        "total_students": total,
        "registered_students": registered,
        "not_registered_students": total - registered,
        "total_departments": len({
            student.department for student in roster_students
        })
    }


@router.get("/roster")
async def get_college_roster(
    search: str | None = Query(default=None),
    department: str | None = Query(default=None),
    registration_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_admin: User = Depends(require_role(UserRole.ADMIN))
):
    if registration_status and registration_status not in {
        "REGISTERED", "NOT_REGISTERED"
    }:
        raise HTTPException(
            status_code=400,
            detail="Invalid registration status."
        )

    query = {}

    if search:
        safe_search = re.escape(search.strip())
        query["$or"] = [
            {"full_name": {"$regex": safe_search, "$options": "i"}},
            {"usn": {"$regex": safe_search, "$options": "i"}}
        ]

    if department:
        query["department"] = department

    roster_students = await StudentRoster.find(query).to_list()

    registered_users = await User.find(
        User.role == UserRole.STUDENT
    ).to_list()

    users_by_usn = {
        user.usn: user
        for user in registered_users
        if user.usn
    }

    results = []

    for student in roster_students:
        user = users_by_usn.get(student.usn)
        is_registered = user is not None

        if registration_status == "REGISTERED" and not is_registered:
            continue

        if registration_status == "NOT_REGISTERED" and is_registered:
            continue

        results.append({
            "id": str(student.id),
            "serial_number": student.serial_number,
            "usn": student.usn,
            "full_name": student.full_name,
            "department": student.department,
            "registered": is_registered,
            "email": user.email if user else None,
            "account_status": user.status.value if user else None
        })

    results.sort(key=lambda item: item["serial_number"])

    total = len(results)
    start = (page - 1) * page_size
    paginated_results = results[start:start + page_size]

    return {
        "students": paginated_results,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }

