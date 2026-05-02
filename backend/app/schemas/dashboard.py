from pydantic import BaseModel

from app.schemas.task import TaskResponse


class TasksPerUser(BaseModel):
    user_id: int
    name: str
    email: str
    total_tasks: int
    done_tasks: int


class DashboardSummary(BaseModel):
    total_tasks: int
    overdue_tasks: int
    status_counts: dict[str, int]
    tasks_per_user: list[TasksPerUser]
    recent_overdue: list[TaskResponse]

