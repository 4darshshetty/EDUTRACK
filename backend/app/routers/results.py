
import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.dependencies import require_role
from app.models.user import User, UserRole
from app.models.academic_result import AcademicResult, ResultStatus, SubjectMark

from app.services.pdf_extractor import extract_pdf_text, PDFExtractionError
from app.services.image_extractor import extract_image_text, ImageExtractionError
from app.services.vtu_parser import parse_vtu_result


router = APIRouter(prefix="/results", tags=["Academic Results"])

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "storage" / "results"


def result_response(result: AcademicResult):
    return {
        "id": str(result.id),
        "usn": result.usn,
        "file_name": result.file_name,
        "status": result.status.value,
        "semester": result.semester,
        "sgpa": result.sgpa,
        "cgpa": result.cgpa,
        "subjects": [
            subject.model_dump()
            for subject in result.subjects
        ],
        "extracted_student_name": result.extracted_student_name,
        "parse_warnings": result.parse_warnings,
        "admin_remarks": result.admin_remarks,
        "uploaded_at": result.uploaded_at,
    }


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_result(
    file: UploadFile = File(...),
    student: User = Depends(require_role(UserRole.STUDENT)),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Please select a file."
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG, JPEG and PNG files are allowed."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB."
        )

    # Verify actual file content and extract text.
    try:
        if extension == ".pdf":
            if not content.startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded file is not a valid PDF."
                )

            extraction = extract_pdf_text(content)

        else:
            extraction = extract_image_text(content)

    except (PDFExtractionError, ImageExtractionError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    parsed = parse_vtu_result(extraction["text"])

    if not parsed["usn"] or not parsed["semester"] or not parsed["subjects"]:
        raise HTTPException(
            status_code=422,
            detail={
                "message": (
                    "Unable to reliably identify the USN, semester "
                    "or subject records. Please upload a clearer VTU marks card."
                ),
                "warnings": parsed["warnings"],
            },
        )

    if parsed["usn"].strip().upper() != (student.usn or "").strip().upper():
        raise HTTPException(
            status_code=403,
            detail="The USN in this marks card does not match your student account."
        )

    subjects = [
        SubjectMark(**subject)
        for subject in parsed["subjects"]
    ]

    file_hash = hashlib.sha256(content).hexdigest()

    duplicate = await AcademicResult.find_one(
        AcademicResult.student_id == student.id,
        AcademicResult.file_hash == file_hash
    )

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="This result file has already been uploaded."
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

    result = AcademicResult(
        student_id=student.id,
        usn=student.usn,
        file_name=Path(file.filename).name,
        file_path=str(stored_path),
        file_hash=file_hash,
        extracted_text=extraction["text"],
        semester=parsed["semester"],
        subjects=subjects,
        extracted_student_name=parsed["student_name"],
        parse_warnings=parsed["warnings"],
        status=ResultStatus.PENDING,
    )

    try:
        stored_path.write_bytes(content)
        await result.insert()

    except Exception:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to save the result. Please try again."
        )

    return {
        "success": True,
        "message": "Result uploaded and extracted. Awaiting admin review.",
        "extraction": {
            "pages": extraction["page_count"],
            "subjects_found": len(subjects),
            "warnings": parsed["warnings"],
        },
        "result": result_response(result),
    }


@router.get("/my")
async def get_my_results(
    student: User = Depends(require_role(UserRole.STUDENT)),
):
    results = await AcademicResult.find(
        AcademicResult.student_id == student.id
    ).sort("-uploaded_at").to_list()

    return {
        "success": True,
        "results": [result_response(item) for item in results],
        "total": len(results),
    }
