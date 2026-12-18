
from fastapi import APIRouter, Depends

from app.core.dependencies import require_role
from app.models.user import User, UserRole
from app.models.academic_result import AcademicResult, ResultStatus


router = APIRouter(
    prefix="/student",
    tags=["Student"],
)


@router.get("/dashboard")
async def student_dashboard(
    student: User = Depends(require_role(UserRole.STUDENT)),
):
    results = await AcademicResult.find(
        AcademicResult.student_id == student.id,
        AcademicResult.status != ResultStatus.REJECTED,
    ).to_list()

    # Latest upload determines the current semester.
    results.sort(
        key=lambda item: item.uploaded_at,
        reverse=True,
    )

    latest_result = results[0] if results else None

    # Display records in semester order.
    display_results = sorted(
        results,
        key=lambda item: (
            item.semester or 0,
            item.uploaded_at,
        )
    )

    academic_results = []

    for result in display_results:
        academic_results.append({
            "id": str(result.id),
            "semester": result.semester,
            "sgpa": result.sgpa,
            "cgpa": result.cgpa,
            "status": result.status.value,
            "uploaded_at": result.uploaded_at,
            "subjects": [
                subject.model_dump()
                for subject in result.subjects
            ],
            "parse_warnings": result.parse_warnings,
        })

    latest_sgpa = next(
        (
            result.sgpa
            for result in display_results
            if result.sgpa is not None
        ),
        None,
    )

    latest_cgpa = next(
        (
            result.cgpa
            for result in display_results
            if result.cgpa is not None
        ),
        None,
    )

    current_semester = (
        latest_result.semester
        if latest_result and latest_result.semester is not None
        else student.current_semester
    )

    return {
        "success": True,
        "student": {
            "id": str(student.id),
            "full_name": student.full_name,
            "email": student.email,
            "usn": student.usn,
            "department": student.department,
            "branch": student.branch,
            "scheme_year": student.scheme_year,
            "current_semester": current_semester,
            "entry_type": student.entry_type,
        },
        "academic_summary": {
            "result_count": len(results),
            "approved_result_count": sum(
                1 for result in results
                if result.status == ResultStatus.APPROVED
            ),
            "latest_sgpa": latest_sgpa,
            "latest_cgpa": latest_cgpa,
        },
        "results": academic_results,
    }
