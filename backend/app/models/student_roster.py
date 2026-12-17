from datetime import datetime, timezone

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class StudentRoster(Document):
    serial_number: int
    usn: str
    full_name: str = Field(min_length=2, max_length=150)
    department: str = Field(min_length=2, max_length=100)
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
