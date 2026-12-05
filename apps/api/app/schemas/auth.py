"""Pydantic schemas for authentication and organization onboarding."""

import uuid

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Create a user, an organization, and an owner membership."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    organization_name: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    """Authenticate an existing user."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """JWT access token and active tenant metadata."""

    access_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    organization_id: uuid.UUID
    role: str


class MeResponse(BaseModel):
    """Current authenticated user and tenant context."""

    user_id: uuid.UUID
    organization_id: uuid.UUID
    email: str
    role: str
