
from fastapi import APIRouter, HTTPException, status

from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster
from app.schemas.auth import (
    StudentRegister,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def build_token_response(user: User) -> TokenResponse:
    token = create_access_token(
        user_id=str(user.id),
        role=user.role.value,
    )

    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=str(user.id),
            full_name=user.full_name,
            email=user.email,
            role=user.role.value,
            status=user.status.value,
            usn=user.usn,
            department=user.department,
            branch=user.branch,
            scheme_year=user.scheme_year,
            current_semester=user.current_semester,
            entry_type=user.entry_type,
        ),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_student(data: StudentRegister):

    email = str(data.email).lower().strip()
    usn = data.usn.strip().upper()

    roster_student = await StudentRoster.find_one(
        StudentRoster.usn == usn
    )

    if not roster_student:
        raise HTTPException(
            status_code=403,
            detail="USN not found in the college student roster. Please contact your college administrator.",
        )

    existing_email = await User.find_one(User.email == email)

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    existing_usn = await User.find_one(User.usn == usn)

    if existing_usn:
        raise HTTPException(
            status_code=409,
            detail="USN already registered",
        )

    user = User(
        full_name=roster_student.full_name,
        email=email,
        password_hash=hash_password(data.password),
        usn=usn,
        department=roster_student.department,
        branch=roster_student.branch,
        scheme_year=roster_student.scheme_year,
        current_semester=None,
        entry_type=roster_student.entry_type,
        role=UserRole.STUDENT,
    )

    await user.insert()

    return build_token_response(user)


async def authenticate(data: LoginRequest, expected_role: UserRole):

    email = str(data.email).lower().strip()

    user = await User.find_one(User.email == email)

    if (
        not user
        or not verify_password(data.password, user.password_hash)
        or user.role != expected_role
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if user.status.value != "ACTIVE":
        raise HTTPException(
            status_code=403,
            detail="Account is not active",
        )

    return build_token_response(user)


@router.post("/student/login", response_model=TokenResponse)
async def student_login(data: LoginRequest):
    return await authenticate(data, UserRole.STUDENT)


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(data: LoginRequest):
    return await authenticate(data, UserRole.ADMIN)
