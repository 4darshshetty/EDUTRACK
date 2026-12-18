
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class StudentRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    usn: str = Field(min_length=5, max_length=30)
    department: str | None = Field(default=None, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    role: str
    status: str

    usn: str | None = None
    department: str | None = None
    branch: str | None = None
    scheme_year: int | None = None
    current_semester: int | None = None
    entry_type: str | None = None

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
