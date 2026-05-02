from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import TaskPriority, TaskStatus
from app.schemas.user import UserResponse


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    due_date: date
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee_id: int


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    due_date: date | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    assignee_id: int | None = None

    @field_validator("description")
    @classmethod
    def empty_description_to_none(cls, value: str | None) -> str | None:
        if value == "":
            return None
        return value


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskResponse(BaseModel):
    id: int
    project_id: int
    title: str
    description: str | None
    due_date: date
    priority: str
    status: str
    assignee_id: int
    created_by_id: int
    created_at: datetime
    updated_at: datetime
    assignee: UserResponse

    model_config = {"from_attributes": True}

