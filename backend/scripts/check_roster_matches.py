import sys
import asyncio
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app
from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster


async def main():
    async with app.router.lifespan_context(app):
        students = await User.find(
            User.role == UserRole.STUDENT
        ).to_list()

        for student in students:
            print("\n------------------------------")
            print("USER USN:", student.usn)

            if not student.usn:
                print("No USN saved")
                continue

            roster = await StudentRoster.find_one(
                StudentRoster.usn == student.usn
            )

            if roster is None:
                print("ROSTER: NOT FOUND")
                continue

            print("ROSTER NAME:", roster.full_name)
            print("DEPARTMENT:", roster.department)
            print("BRANCH:", roster.branch)
            print("SCHEME:", roster.scheme_year)


if __name__ == "__main__":
    asyncio.run(main())
