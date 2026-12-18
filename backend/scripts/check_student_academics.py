
import sys
import asyncio
from pathlib import Path

# Add backend directory to Python import path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app
from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster
from app.models.academic_result import AcademicResult, ResultStatus


async def main():
    # Use the same MongoDB initialization as the FastAPI application
    async with app.router.lifespan_context(app):

        students = await User.find(
            User.role == UserRole.STUDENT
        ).to_list()

        print("\n========== EDUTRACK ACADEMIC DATA AUDIT ==========")
        print(f"Total student accounts: {len(students)}")

        missing_branch = 0
        missing_scheme = 0
        missing_current_semester = 0
        missing_roster = 0
        missing_marks_card = 0

        print("\n========== STUDENT RECORD CHECK ==========")

        for student in students:

            roster = None

            if student.usn:
                roster = await StudentRoster.find_one(
                    StudentRoster.usn == student.usn
                )

            if not roster:
                missing_roster += 1

            if not student.branch:
                missing_branch += 1

            if not student.scheme_year:
                missing_scheme += 1

            if not student.current_semester:
                missing_current_semester += 1

            # Find the latest non-rejected uploaded marks card
            results = await AcademicResult.find(
                AcademicResult.student_id == student.id,
                AcademicResult.status != ResultStatus.REJECTED,
            ).sort("-uploaded_at").to_list()

            latest_result = results[0] if results else None

            if not latest_result:
                missing_marks_card += 1

            print(
                f"USN: {student.usn or 'MISSING'} | "
                f"Branch: {student.branch or 'MISSING'} | "
                f"Scheme: {student.scheme_year or 'MISSING'} | "
                f"Saved Semester: {student.current_semester or 'MISSING'} | "
                f"Latest Marks Card Semester: "
                f"{latest_result.semester if latest_result else 'NOT UPLOADED'}"
            )

        print("\n========== AUDIT SUMMARY ==========")
        print(f"Missing branch: {missing_branch}")
        print(f"Missing VTU scheme: {missing_scheme}")
        print(f"Missing saved semester: {missing_current_semester}")
        print(f"Missing roster match: {missing_roster}")
        print(f"No non-rejected marks card: {missing_marks_card}")

        print("\n========== AUDIT COMPLETE ==========")
        print("This script did not modify any database records.")


if __name__ == "__main__":
    asyncio.run(main())
