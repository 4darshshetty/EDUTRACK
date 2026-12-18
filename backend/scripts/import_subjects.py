
import argparse
import asyncio
import csv
from datetime import datetime, timezone
from pathlib import Path

from beanie import init_beanie
from pymongo import AsyncMongoClient, UpdateOne

from app.core.config import settings
from app.models.subject_master import SubjectMaster


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CSV_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "VTU_All_Subjects_Codes_Credits.csv"
)

REQUIRED_COLUMNS = [
    "Branch Name",
    "VTU Scheme",
    "Semester",
    "Subject Code",
    "Subject Name",
    "Subject Credits",
    "Subject Type",
    "Elective or Mandatory",
]


# --------------------------------------------------
# CSV VALIDATION
# --------------------------------------------------

def load_subjects():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Subject CSV file not found: {CSV_PATH}"
        )

    records = []
    seen_keys = set()

    with CSV_PATH.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames != REQUIRED_COLUMNS:
            raise ValueError(
                "CSV headers do not match expected columns.\n"
                f"Expected: {REQUIRED_COLUMNS}\n"
                f"Found: {reader.fieldnames}"
            )

        for row_number, row in enumerate(reader, start=2):

            cleaned = {
                key: (value or "").strip()
                for key, value in row.items()
            }

            if any(not value for value in cleaned.values()):
                raise ValueError(
                    f"Empty field found at CSV row {row_number}."
                )

            try:
                scheme = int(cleaned["VTU Scheme"])
                semester = int(cleaned["Semester"])
                credits = float(cleaned["Subject Credits"])

            except ValueError as exc:
                raise ValueError(
                    f"Invalid numeric value at row {row_number}."
                ) from exc

            if scheme not in (2022, 2025):
                raise ValueError(
                    f"Unsupported VTU scheme at row {row_number}: "
                    f"{scheme}"
                )

            if not 1 <= semester <= 8:
                raise ValueError(
                    f"Invalid semester at row {row_number}: "
                    f"{semester}"
                )

            if credits < 0:
                raise ValueError(
                    f"Negative credits at row {row_number}."
                )

            record = {
                "branch_name": cleaned["Branch Name"],
                "vtu_scheme": scheme,
                "semester": semester,
                "subject_code": cleaned["Subject Code"].upper(),
                "subject_name": cleaned["Subject Name"],
                "subject_credits": credits,
                "subject_type": cleaned["Subject Type"],
                "elective_or_mandatory": cleaned[
                    "Elective or Mandatory"
                ],
            }

            key = (
                record["branch_name"],
                record["vtu_scheme"],
                record["semester"],
                record["subject_code"],
            )

            if key in seen_keys:
                raise ValueError(
                    f"Duplicate subject key at row {row_number}: "
                    f"{key}"
                )

            seen_keys.add(key)
            records.append(record)

    if not records:
        raise ValueError("No subject records found in CSV.")

    return records


# --------------------------------------------------
# DATABASE IMPORT
# --------------------------------------------------

async def import_subjects(records):

    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000,
    )

    try:
        await client.admin.command("ping")

        database = client[settings.DATABASE_NAME]

        await init_beanie(
            database=database,
            document_models=[SubjectMaster],
        )

        collection = database["subject_master"]

        before_count = await collection.count_documents({})

        now = datetime.now(timezone.utc)

        operations = []

        for record in records:

            operations.append(
                UpdateOne(
                    {
                        "branch_name": record["branch_name"],
                        "vtu_scheme": record["vtu_scheme"],
                        "semester": record["semester"],
                        "subject_code": record["subject_code"],
                    },
                    {
                        "$set": {
                            **record,
                            "updated_at": now,
                        },
                        "$setOnInsert": {
                            "created_at": now,
                        },
                    },
                    upsert=True,
                )
            )

        result = await collection.bulk_write(
            operations,
            ordered=False,
        )

        after_count = await collection.count_documents({})

        print("\nSUBJECT IMPORT COMPLETED")
        print("=" * 40)

        print(f"CSV records        : {len(records)}")
        print(f"Inserted           : {result.upserted_count}")
        print(f"Matched            : {result.matched_count}")
        print(f"Modified           : {result.modified_count}")
        print(f"Before DB records  : {before_count}")
        print(f"After DB records   : {after_count}")

    finally:
        await client.close()


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="VTU Subject Master CSV Importer"
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Import validated subjects into MongoDB.",
    )

    args = parser.parse_args()

    records = load_subjects()

    branches = sorted({
        record["branch_name"]
        for record in records
    })

    schemes = sorted({
        record["vtu_scheme"]
        for record in records
    })

    semesters = sorted({
        record["semester"]
        for record in records
    })

    print("\nVTU SUBJECT CSV VALIDATION")
    print("=" * 40)

    print(f"CSV file        : {CSV_PATH}")
    print(f"Valid records   : {len(records)}")
    print(f"Unique branches : {len(branches)}")
    print(f"Branches        : {branches}")
    print(f"VTU schemes     : {schemes}")
    print(f"Semesters       : {semesters}")

    if not args.apply:
        print("\nDRY RUN MODE")
        print("No database changes were made.")
        print("Use --apply to import validated records.")
        return

    asyncio.run(import_subjects(records))


if __name__ == "__main__":
    main()
