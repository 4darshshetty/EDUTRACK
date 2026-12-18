
import argparse
import asyncio
import re

from pymongo import AsyncMongoClient, UpdateOne

from app.core.config import settings


def get_admission_year(usn: str):
    usn = (usn or "").strip().upper()

    # Example: 4MK24IS055 -> 2024
    vtu_match = re.match(r"^\d[A-Z]{2}(\d{2})", usn)

    if vtu_match:
        return 2000 + int(vtu_match.group(1))

    # Example: 2026CSEAIML01 -> 2026
    modern_match = re.match(r"^(20\d{2})", usn)

    if modern_match:
        return int(modern_match.group(1))

    return None


def get_scheme(admission_year: int):
    if 2022 <= admission_year <= 2024:
        return 2022

    if 2025 <= admission_year <= 2026:
        return 2025

    return None


async def main():
    parser = argparse.ArgumentParser(
        description="Assign VTU schemes using admission year."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply scheme assignments to MongoDB.",
    )
    args = parser.parse_args()

    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000,
    )

    try:
        await client.admin.command("ping")

        collection = client[settings.DATABASE_NAME]["student_roster"]

        records = await collection.find(
            {},
            {
                "_id": 1,
                "usn": 1,
                "branch": 1,
                "scheme_year": 1,
            },
        ).to_list(length=None)

        operations = []
        year_counts = {}
        scheme_counts = {}
        missing_branch_count = 0
        unmapped = []

        print("\nSTUDENT VTU SCHEME MAPPING")
        print("=" * 55)

        for student in records:
            usn = student.get("usn", "")
            admission_year = get_admission_year(usn)

            if admission_year is None:
                unmapped.append((usn, "Unrecognized USN format"))
                continue

            scheme = get_scheme(admission_year)

            if scheme is None:
                unmapped.append(
                    (usn, f"Unsupported admission year: {admission_year}")
                )
                continue

            year_counts[admission_year] = (
                year_counts.get(admission_year, 0) + 1
            )

            scheme_counts[scheme] = scheme_counts.get(scheme, 0) + 1

            if not student.get("branch"):
                missing_branch_count += 1

            # Scheme assignment does not depend on branch assignment.
            if student.get("scheme_year") != scheme:
                operations.append(
                    UpdateOne(
                        {"_id": student["_id"]},
                        {"$set": {"scheme_year": scheme}},
                    )
                )

        print("\nADMISSION YEAR DISTRIBUTION")
        for year, count in sorted(year_counts.items()):
            print(f"{year}: {count} students")

        print("\nSCHEME DISTRIBUTION")
        for scheme, count in sorted(scheme_counts.items()):
            print(f"{scheme} Scheme: {count} students")

        print("\nSUMMARY")
        print("-" * 55)
        print(f"Total roster records : {len(records)}")
        print(f"Records to update    : {len(operations)}")
        print(f"Missing branch       : {missing_branch_count}")
        print(f"Unrecognized records : {len(unmapped)}")

        if unmapped:
            print("\nUNMAPPED USNs")
            for usn, reason in unmapped:
                print(f"{usn}: {reason}")

        if not args.apply:
            print("\nDRY RUN: No database changes made.")
            print("Review the output before using --apply.")
            return

        if unmapped:
            print("\nIMPORT CANCELLED.")
            print("Resolve unrecognized USNs before applying.")
            return

        if operations:
            result = await collection.bulk_write(
                operations,
                ordered=True,
            )

            print("\nSCHEME MAPPING COMPLETED")
            print(f"Matched records  : {result.matched_count}")
            print(f"Modified records : {result.modified_count}")
        else:
            print("\nAll scheme assignments are already correct.")

        verified = await collection.count_documents({
            "scheme_year": {"$in": [2022, 2025]}
        })

        print(f"Records with assigned schemes: {verified}")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
