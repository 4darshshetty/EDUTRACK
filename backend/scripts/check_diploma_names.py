import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster


async def main():
    async with app.router.lifespan_context(app):
        for usn in ["4MK25IS400", "4MK25IS401"]:
            user = await User.find_one(
                User.usn == usn,
                User.role == UserRole.STUDENT
            )
            roster = await StudentRoster.find_one(
                StudentRoster.usn == usn
            )

            print("\n--------------------------")
            print("USN:", usn)
            print("USER NAME:", repr(user.full_name) if user else "NOT FOUND")
            print("ROSTER NAME:", repr(roster.full_name) if roster else "NOT FOUND")


if __name__ == "__main__":
    asyncio.run(main())
