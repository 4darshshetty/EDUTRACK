
import asyncio
import getpass

from pymongo import AsyncMongoClient
from beanie import init_beanie

from app.core.config import settings
from app.core.security import hash_password
from app.models.user import User, UserRole, UserStatus


async def create_admin():
    print("\n===== EDUTRACK ADMIN SETUP =====")

    name = input("Admin full name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if len(name) < 2:
        print("Error: Enter a valid name.")
        return

    if len(password) < 12:
        print("Error: Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000
    )

    try:
        await client.admin.command("ping")

        await init_beanie(
            database=client[settings.DATABASE_NAME],
            document_models=[User]
        )

        existing = await User.find_one(User.email == email)

        if existing:
            print("Error: This email is already registered.")
            return

        admin = User(
            full_name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
        )

        await admin.insert()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: ADMIN")
        print("Password: Never stored in plain text.")

    except Exception as error:
        print("Admin creation failed:", str(error))

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(create_admin())
