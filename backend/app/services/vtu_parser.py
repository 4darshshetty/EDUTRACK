import re


SUBJECT_CODE_RE = re.compile(r"^[A-Z]{2,5}\d{3,4}[A-Z]?$")
USN_RE = re.compile(r"\b\d[A-Z]{2}\d{2}[A-Z]{2}\d{3}\b")
SEMESTER_RE = re.compile(r"Semester\s*:\s*(\d+)", re.IGNORECASE)
NUMBER_RE = re.compile(r"^\d+(?:\.\d+)?$")
RESULT_CODES = {"P", "F", "A", "W", "X", "NE", "NA"}


def parse_vtu_result(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    usn_match = USN_RE.search(text)
    semester_match = SEMESTER_RE.search(text)

    student_name = None

    for index, line in enumerate(lines):
        if line.lower() == "student name" and index + 1 < len(lines):
            student_name = lines[index + 1]
            break

    subject_indexes = [
        index
        for index, line in enumerate(lines)
        if SUBJECT_CODE_RE.fullmatch(line)
    ]

    subjects = []
    warnings = []

    for position, start in enumerate(subject_indexes):
        end = (
            subject_indexes[position + 1]
            if position + 1 < len(subject_indexes)
            else len(lines)
        )

        block = lines[start + 1:end]
        result_index = next(
            (
                i for i, line in enumerate(block)
                if line.upper() in RESULT_CODES
            ),
            None,
        )

        if result_index is None:
            warnings.append(
                f"Could not identify result status for {lines[start]}."
            )
            continue

        before_result = block[:result_index]

        mark_indexes = [
            i for i, line in enumerate(before_result)
            if NUMBER_RE.fullmatch(line)
        ]

        if len(mark_indexes) < 3:
            warnings.append(
                f"Could not reliably extract marks for {lines[start]}."
            )
            continue

        first_mark = mark_indexes[0]
        name_parts = before_result[:first_mark]

        subject_name = " ".join(name_parts).strip()
        marks = [
            float(before_result[i])
            for i in mark_indexes[-3:]
        ]

        if not subject_name:
            warnings.append(
                f"Subject name missing for {lines[start]}."
            )
            continue

        internal, external, total = marks

        if internal + external != total:
            warnings.append(
                f"Marks total mismatch for {lines[start]}."
            )

        subjects.append({
            "subject_code": lines[start],
            "subject_name": subject_name,
            "internal_marks": internal,
            "external_marks": external,
            "total_marks": total,
            "result": block[result_index].upper(),
        })

    if not usn_match:
        warnings.append("USN was not detected.")

    if not semester_match:
        warnings.append("Semester was not detected.")

    if not subjects:
        warnings.append("No subject records could be extracted.")

    return {
        "usn": usn_match.group(0) if usn_match else None,
        "student_name": student_name,
        "semester": int(semester_match.group(1)) if semester_match else None,
        "subjects": subjects,
        "subject_count": len(subjects),
        "warnings": warnings,
        "ready_for_review": bool(
            usn_match and semester_match and subjects and not warnings
        ),
    }
