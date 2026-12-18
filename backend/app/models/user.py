
from datetime import datetime, timezone
from enum import Enum

from beanie import Document
from pydantic import EmailStr, Field
from pymongo import ASCENDING, IndexModel


class UserRole(str, Enum):
    STUDENT = "STUDENT"
    ADMIN = "ADMIN"


class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class User(Document):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password_hash: str

    role: UserRole = UserRole.STUDENT
    status: UserStatus = UserStatus.ACTIVE

    usn: str | None = None
    department: str | None = None
    branch: str | None = None

    scheme_year: int | None = Field(default=None, ge=2022, le=2025)
    current_semester: int | None = Field(default=None, ge=1, le=8)

    # REGULAR or DIPLOMA (Lateral Entry)
    entry_type: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "users"
        indexes = [
            IndexModel(
                [("email", ASCENDING)],
                unique=True,
            ),
            IndexModel(
                [("usn", ASCENDING)],
                unique=True,
                sparse=True,
            ),
        ]
