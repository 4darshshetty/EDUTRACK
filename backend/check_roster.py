
import asyncio

from app.main import app
from app.models.student_roster import StudentRoster


async def check_roster():
    async with app.router.lifespan_context(app):
        usn = "4MK25IS400"

        student = await StudentRoster.find_one(
            StudentRoster.usn == usn
        )

        if student is None:
            print("Roster record not found")
            return

        print({
            "usn": student.usn,
            "department": student.department,
            "branch": student.branch,
            "scheme_year": student.scheme_year,
            "current_semester": student.current_semester,
        })


if __name__ == "__main__":
    asyncio.run(check_roster())
