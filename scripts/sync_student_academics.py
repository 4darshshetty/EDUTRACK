
import asyncio

from datetime import datetime, timezone

from app.main import app
from app.models.user import User, UserRole
from app.models.student_roster import StudentRoster


async def sync_student_academics():
    async with app.router.lifespan_context(app):

        users = await User.find(
            User.role == UserRole.STUDENT
        ).to_list()

        updated = 0
        skipped = 0

        for user in users:

            if not user.usn:
                skipped += 1
                continue

            roster = await StudentRoster.find_one(
                StudentRoster.usn == user.usn
            )

            if roster is None:
                skipped += 1
                continue

            changes = False

            if roster.branch and user.branch != roster.branch:
                user.branch = roster.branch
                changes = True

            if (
                roster.scheme_year is not None
                and user.scheme_year != roster.scheme_year
            ):
                user.scheme_year = roster.scheme_year
                changes = True

            if (
                roster.current_semester is not None
                and user.current_semester != roster.current_semester
            ):
                user.current_semester = roster.current_semester
                changes = True

            if user.department != roster.department:
                user.department = roster.department
                changes = True

            if changes:
                user.updated_at = datetime.now(timezone.utc)
                await user.save()
                updated += 1

        print("\nAcademic synchronization completed.")
        print(f"Student accounts checked: {len(users)}")
        print(f"Accounts updated: {updated}")
        print(f"Accounts skipped: {skipped}")


if __name__ == "__main__":
    asyncio.run(sync_student_academics())
