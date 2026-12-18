import sys
import asyncio
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster


STUDENTS = {
    "4MK25IS400": "ADARSH SHETTY",
    "4MK25IS401": "RAGHAVENDRA K N",
}


async def main():
    async with app.router.lifespan_context(app):

        verified_records = []

        # Verify both students before changing anything
        for usn, expected_roster_name in STUDENTS.items():

            user = await User.find_one(
                User.usn == usn,
                User.role == UserRole.STUDENT
            )

            roster = await StudentRoster.find_one(
                StudentRoster.usn == usn
            )

            if user is None:
                raise RuntimeError(f"User not found: {usn}")

            if roster is None:
                raise RuntimeError(f"Roster not found: {usn}")

            if roster.full_name.strip().upper() != expected_roster_name:
                raise RuntimeError(
                    f"Roster name mismatch for {usn}. No updates made."
                )

            if roster.department.strip().upper() != "ISE":
                raise RuntimeError(
                    f"Unexpected department for {usn}. No updates made."
                )

            verified_records.append((user, roster))

        # Update only after both records pass verification
        now = datetime.now(timezone.utc)

        for user, roster in verified_records:

            for record in (user, roster):
                record.department = "ISE"
                record.branch = "ISE"
                record.scheme_year = 2022
                record.current_semester = 5
                record.entry_type = "DIPLOMA"
                record.updated_at = now
                await record.save()

            print("\nUPDATED SUCCESSFULLY")
            print("USN:", user.usn)
            print("Account name preserved:", user.full_name)
            print("Roster name:", roster.full_name)
            print("Branch: ISE")
            print("Scheme: 2022")
            print("Semester: 5")
            print("Entry type: DIPLOMA")

        print("\nTotal users updated: 2")
        print("Total roster records updated: 2")


if __name__ == "__main__":
    asyncio.run(main())
