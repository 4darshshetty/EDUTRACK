import argparse
import asyncio
from datetime import datetime, timezone

from pymongo import AsyncMongoClient, UpdateMany

from app.core.config import settings


DEPARTMENT_BRANCH_MAP = {
    "AIML": "AIML",
    "CSE": "CSE",
    "CSE AIML": "CSE (AIML)",
    "CSE CS": "CSE",
    "CSE DS": "CSE (DS)",
    "ECE": "ECE",
    "ISE": "ISE",
}


async def main():
    parser = argparse.ArgumentParser(
        description="Map college departments to VTU subject branches."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply branch mappings to MongoDB.",
    )
    args = parser.parse_args()

    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000,
    )

    try:
        await client.admin.command("ping")
        collection = client[settings.DATABASE_NAME]["student_roster"]

        operations = []
        total_to_map = 0

        print("\nSTUDENT BRANCH MAPPING")
        print("=" * 50)

        for department, branch in DEPARTMENT_BRANCH_MAP.items():
            count = await collection.count_documents({
                "department": department
            })

            print(f"{department:<15} -> {branch:<15} : {count} students")

            if count:
                total_to_map += count
                operations.append(
                    UpdateMany(
                        {"department": department},
                        {
                            "$set": {
                                "branch": branch,
                                "updated_at": datetime.now(timezone.utc),
                            }
                        },
                    )
                )

        unmapped = await collection.count_documents({
            "department": {
                "$nin": list(DEPARTMENT_BRANCH_MAP.keys())
            }
        })

        print("-" * 50)
        print(f"Students to map  : {total_to_map}")
        print(f"Unmapped records : {unmapped}")

        if not args.apply:
            print("\nDRY RUN MODE")
            print("No database changes were made.")
            print("Use --apply after reviewing the mapping.")
            return

        if operations:
            result = await collection.bulk_write(
                operations,
                ordered=True,
            )
            print("\nBRANCH MAPPING COMPLETED")
            print(f"Matched records  : {result.matched_count}")
            print(f"Modified records : {result.modified_count}")

        mapped_count = await collection.count_documents({
            "branch": {
                "$in": list(set(DEPARTMENT_BRANCH_MAP.values()))
            }
        })

        print(f"Records with mapped branches: {mapped_count}")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
