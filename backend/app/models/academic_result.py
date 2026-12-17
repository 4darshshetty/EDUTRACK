from datetime import datetime, timezone
from enum import Enum

from beanie import Document, PydanticObjectId
from pydantic import BaseModel, Field
from pymongo import ASCENDING, IndexModel


class ResultStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class SubjectMark(BaseModel):
    subject_code: str
    subject_name: str

    internal_marks: float | None = None
    external_marks: float | None = None
    total_marks: float | None = None

    max_internal_marks: float | None = None
    max_external_marks: float | None = None
    max_total_marks: float | None = None

    result: str | None = None
    letter_grade: str | None = None
    credits: float | None = None
    grade_point: float | None = None


class AcademicResult(Document):
    student_id: PydanticObjectId
    usn: str

    file_name: str
    file_path: str
    file_hash: str

    status: ResultStatus = ResultStatus.PENDING

    extracted_text: str | None = None
    semester: int | None = None
    sgpa: float | None = None
    cgpa: float | None = None

    subjects: list[SubjectMark] = Field(default_factory=list)
    extracted_student_name: str | None = None
    parse_warnings: list[str] = Field(default_factory=list)

    admin_remarks: str | None = None
    reviewed_by: PydanticObjectId | None = None
    reviewed_at: datetime | None = None

    uploaded_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "academic_results"
        indexes = [
            IndexModel(
                [("student_id", ASCENDING), ("file_hash", ASCENDING)],
                unique=True
            ),
            IndexModel([("usn", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("uploaded_at", ASCENDING)])
        ]

