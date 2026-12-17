from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.core.dependencies import require_role
from app.models.user import User, UserRole
from app.models.academic_result import (
    AcademicResult,
    ResultStatus,
    SubjectMark,
)


router = APIRouter(prefix="/admin/results", tags=["Admin Result Review"])


class ResultReviewRequest(BaseModel):
    status: Literal["APPROVED", "REJECTED"]
    semester: int | None = Field(default=None, ge=1, le=8)
    sgpa: float | None = Field(default=None, ge=0, le=10)
    cgpa: float | None = Field(default=None, ge=0, le=10)
    subjects: list[SubjectMark] | None = None
    remarks: str | None = Field(default=None, max_length=1000)


def result_data(result: AcademicResult):
    return {
        "id": str(result.id),
        "student_id": str(result.student_id),
        "usn": result.usn,
        "extracted_student_name": result.extracted_student_name,
        "file_name": result.file_name,
        "status": result.status.value,
        "semester": result.semester,
        "sgpa": result.sgpa,
        "cgpa": result.cgpa,
        "subjects": [
            subject.model_dump()
            for subject in result.subjects
        ],
        "parse_warnings": result.parse_warnings,
        "admin_remarks": result.admin_remarks,
        "uploaded_at": result.uploaded_at,
        "reviewed_at": result.reviewed_at,
    }


@router.get("")
async def list_results(
    result_status: ResultStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    admin: User = Depends(require_role(UserRole.ADMIN)),
):
    query = {}

    if result_status:
        query["status"] = result_status.value

    total = await AcademicResult.find(query).count()

    results = await (
        AcademicResult.find(query)
        .sort("-uploaded_at")
        .skip((page - 1) * page_size)
        .limit(page_size)
        .to_list()
    )

    return {
        "success": True,
        "results": [result_data(item) for item in results],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size,
        },
    }


@router.get("/{result_id}/file")
async def view_result_file(
    result_id: str,
    admin: User = Depends(require_role(UserRole.ADMIN)),
):
    try:
        object_id = PydanticObjectId(result_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid result ID")

    result = await AcademicResult.get(object_id)

    if not result:
        raise HTTPException(status_code=404, detail="Result not found")

    file_path = Path(result.file_path).resolve()

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="PDF file not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=result.file_name,
        content_disposition_type="inline",
    )


@router.patch("/{result_id}/review")
async def review_result(
    result_id: str,
    payload: ResultReviewRequest,
    admin: User = Depends(require_role(UserRole.ADMIN)),
):
    try:
        object_id = PydanticObjectId(result_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid result ID")

    result = await AcademicResult.get(object_id)

    if not result:
        raise HTTPException(status_code=404, detail="Result not found")

    if result.status != ResultStatus.PENDING:
        raise HTTPException(
            status_code=409,
            detail="This result has already been reviewed.",
        )

    if payload.status == "APPROVED":
        if payload.semester is None:
            raise HTTPException(
                status_code=422,
                detail="Semester is required for approval.",
            )

        if payload.subjects is not None:
            result.subjects = payload.subjects

        if not result.subjects:
            raise HTTPException(
                status_code=422,
                detail="At least one subject is required for approval.",
            )

        if payload.sgpa is None or payload.cgpa is None:
            raise HTTPException(
                status_code=422,
                detail="SGPA and CGPA must be supplied for approval.",
            )

        result.semester = payload.semester
        result.sgpa = payload.sgpa
        result.cgpa = payload.cgpa

    elif payload.subjects is not None:
        result.subjects = payload.subjects

    result.status = ResultStatus(payload.status)
    result.admin_remarks = payload.remarks
    result.reviewed_by = admin.id
    result.reviewed_at = datetime.now(timezone.utc)
    result.updated_at = datetime.now(timezone.utc)

    await result.save()

    return {
        "success": True,
        "message": f"Result {payload.status.lower()} successfully.",
        "result": result_data(result),
    }
