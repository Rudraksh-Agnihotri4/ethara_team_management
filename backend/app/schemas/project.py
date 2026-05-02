from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserResponse


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=2000)


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_by_id: int
    created_at: datetime
    updated_at: datetime
    member_count: int = 0
    task_count: int = 0

    model_config = {"from_attributes": True}


class ProjectMemberAdd(BaseModel):
    email: EmailStr


class ProjectMemberResponse(BaseModel):
    id: int
    project_id: int
    user: UserResponse
    joined_at: datetime

    model_config = {"from_attributes": True}

