import asyncio
import csv
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook
from pymongo import AsyncMongoClient, UpdateOne

from app.core.config import settings
from app.models.student_roster import StudentRoster
from beanie import init_beanie


BASE_DIR = Path(__file__).resolve().parents[1]
EXCEL_FILE = BASE_DIR / "data" / "StudentList.xlsx"
REPORT_DIR = BASE_DIR / "data" / "reports"

COLUMN_MAP = {
    "SI.NO": "serial",
    "UNIVERSITY REGNO": "usn",
    "NAME": "name",
    "DEPARTMENT": "department",
}


def normalize(value):
    if value is None:
        return ""
    return str(value).strip()


def normalize_usn(value):
    return re.sub(r"\s+", "", normalize(value)).upper()


def main_rows():
    if not EXCEL_FILE.exists():
        raise FileNotFoundError(
            f"Excel file not found: {EXCEL_FILE}"
        )

    workbook = load_workbook(
        EXCEL_FILE,
        read_only=True,
        data_only=True
    )
    sheet = workbook.active

    headers = {
        normalize(cell.value).upper(): index
        for index, cell in enumerate(sheet[1])
    }

    missing_columns = [
        name for name in COLUMN_MAP
        if name not in headers
    ]
    if missing_columns:
        raise ValueError(
            f"Missing Excel columns: {missing_columns}"
        )

    records = []
    review = []
    seen_usns = set()
    duplicate_count = 0
    demo_count = 0

    for row_number, row in enumerate(
        sheet.iter_rows(min_row=2, values_only=True),
        start=2
    ):
        serial_raw = row[headers["SI.NO"]]
        usn = normalize_usn(row[headers["UNIVERSITY REGNO"]])
        name = normalize(row[headers["NAME"]])
        department = normalize(row[headers["DEPARTMENT"]]).upper()

        if not any((serial_raw, usn, name, department)):
            continue

        if department == "DEMO" or "DEMO" in name.upper():
            demo_count += 1
            continue

        if not usn:
            review.append({
                "excel_row": row_number,
                "serial_number": normalize(serial_raw),
                "usn": "",
                "full_name": name,
                "department": department,
                "reason": "Missing USN",
            })
            continue

        if usn in seen_usns:
            duplicate_count += 1
            review.append({
                "excel_row": row_number,
                "serial_number": normalize(serial_raw),
                "usn": usn,
                "full_name": name,
                "department": department,
                "reason": "Duplicate USN in workbook",
            })
            continue

        seen_usns.add(usn)

        if not name or len(name) < 2 or not department:
            review.append({
                "excel_row": row_number,
                "serial_number": normalize(serial_raw),
                "usn": usn,
                "full_name": name,
                "department": department,
                "reason": "Missing or invalid name/department",
            })
            continue

        try:
            serial_number = int(serial_raw)
        except (TypeError, ValueError):
            serial_number = row_number - 1

        records.append({
            "serial_number": serial_number,
            "usn": usn,
            "full_name": name,
            "department": department,
            "source": "COLLEGE_MASTER",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        })

    workbook.close()
    return records, review, demo_count, duplicate_count


async def import_records(records):
    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000
    )

    try:
        await client.admin.command("ping")
        database = client[settings.DATABASE_NAME]

        await init_beanie(
            database=database,
            document_models=[StudentRoster]
        )

        collection = database[StudentRoster.Settings.name]

        operations = [
            UpdateOne(
                {"usn": record["usn"]},
                {"$setOnInsert": record},
                upsert=True,
            )
            for record in records
        ]

        inserted = 0
        if operations:
            result = await collection.bulk_write(
                operations,
                ordered=False
            )
            inserted = result.upserted_count

        total = await collection.count_documents({})

        return inserted, total

    finally:
        await client.close()


async def run():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    records, review, demo_count, duplicate_count = main_rows()

    inserted, total = await import_records(records)

    review_file = REPORT_DIR / "student_roster_review.csv"

    if review:
        with review_file.open(
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "excel_row",
                    "serial_number",
                    "usn",
                    "full_name",
                    "department",
                    "reason",
                ]
            )
            writer.writeheader()
            writer.writerows(review)

    print("\nEDUTRACK COLLEGE ROSTER IMPORT")
    print("--------------------------------")
    print(f"Eligible source records : {len(records)}")
    print(f"New records inserted    : {inserted}")
    print(f"Existing roster records : {len(records) - inserted}")
    print(f"Demo rows excluded      : {demo_count}")
    print(f"Duplicate source USNs   : {duplicate_count}")
    print(f"Records for review      : {len(review)}")
    print(f"Total MongoDB roster    : {total}")

    if review:
        print(f"Review report           : {review_file}")


if __name__ == "__main__":
    asyncio.run(run())
