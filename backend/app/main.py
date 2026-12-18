from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import AsyncMongoClient
from beanie import init_beanie

from app.core.config import settings
from app.models.user import User
from app.models.student_roster import StudentRoster
from app.models.academic_result import AcademicResult
from app.models.subject_master import SubjectMaster
from app.routers.auth import router as auth_router
from app.routers.profile import router as profile_router
from app.routers.admin import router as admin_router
from app.routers.admin_results import router as admin_results_router
from app.routers.student import router as student_router
from app.routers.results import router as results_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncMongoClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000
    )

    try:
        await client.admin.command("ping")

        database = client[settings.DATABASE_NAME]

        await init_beanie(
            database=database,
            document_models=[
    User,
    StudentRoster,
    AcademicResult,
    SubjectMaster
]
        )

        app.state.mongodb_client = client
        app.state.database = database

        print("MongoDB connected successfully!")
        print("Beanie initialized successfully!")

        yield

    finally:
        await client.close()
        print("MongoDB connection closed.")


app = FastAPI(
    title=settings.APP_NAME,
    description="VTU Student Academic Performance Analytics Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(profile_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(admin_results_router, prefix="/api/v1")
app.include_router(student_router, prefix="/api/v1")
app.include_router(results_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Welcome to EduTrack API",
        "version": "1.0.0"
    }


@app.get("/api/v1/health")
async def health():
    await app.state.database.command("ping")
    return {
        "success": True,
        "api": "running",
        "database": "connected"
    }




