
from datetime import datetime, timezone

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class SubjectMaster(Document):
    branch_name: str
    vtu_scheme: int = Field(ge=2022, le=2025)
    semester: int = Field(ge=1, le=8)

    subject_code: str
    subject_name: str
    subject_credits: float = Field(ge=0)

    subject_type: str
    elective_or_mandatory: str

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "subject_master"
        indexes = [
            IndexModel(
                [
                    ("branch_name", ASCENDING),
                    ("vtu_scheme", ASCENDING),
                    ("semester", ASCENDING),
                    ("subject_code", ASCENDING),
                ],
                unique=True,
            ),
            IndexModel([("subject_code", ASCENDING)]),
            IndexModel(
                [
                    ("branch_name", ASCENDING),
                    ("vtu_scheme", ASCENDING),
                    ("semester", ASCENDING),
                ]
            ),
        ]
