from pydantic import BaseModel, EmailStr, Field
import re
from pydantic import field_validator
from typing import Optional
from datetime import datetime
from uuid import UUID
from pydantic import ConfigDict


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr = Field(..., format="email")

    @field_validator("username")
    @classmethod
    def validate_username(cls, v):
        if not re.match(r"^[a-zA-Z0-9]+$", v):
            raise ValueError("Username must contain only letters and numbers")
        return v


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if not len(v) >= 8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one number")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};:'\"\\|,.<>\/?]", v):
            raise ValueError("Password must contain at least one special character")
        return v


class UserLogin(BaseModel):
    email: EmailStr = Field(..., format="email")
    password: str = Field(..., min_length=8, max_length=100)


class UserResponse(UserBase):
    id: UUID = Field(..., description="The unique identifier for the user")
    created_at: datetime = Field(
        ..., description="The date and time the user was created"
    )

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = Field(None, format="email")
    password: Optional[str] = Field(None, min_length=8, max_length=100)

    model_config = ConfigDict(from_attributes=True)

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not re.match(r"^[a-zA-Z0-9]+$", v):
            raise ValueError("Username must contain only letters and numbers")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not len(v) >= 8:
            raise ValueError("Password must be at least 8 characters long")
        if v is not None and not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if v is not None and not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if v is not None and not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one number")
        if v is not None and not re.search(
            r"[!@#$%^&*()_+\-=\[\]{};:'\"\\|,.<>\/?]", v
        ):
            raise ValueError("Password must contain at least one special character")
        return v
