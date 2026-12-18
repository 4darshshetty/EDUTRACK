
from datetime import datetime, timezone

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class StudentRoster(Document):
    serial_number: int
    usn: str
    full_name: str = Field(min_length=2, max_length=150)

    department: str = Field(min_length=2, max_length=100)
    branch: str | None = None

    scheme_year: int | None = Field(default=None, ge=2022, le=2025)
    current_semester: int | None = Field(default=None, ge=1, le=8)

    # REGULAR or DIPLOMA (Lateral Entry)
    entry_type: str | None = None

    source: str = "COLLEGE_MASTER"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "student_roster"
        indexes = [
            IndexModel(
                [("usn", ASCENDING)],
                unique=True,
            ),
            IndexModel(
                [("department", ASCENDING)],
            ),
        ]
