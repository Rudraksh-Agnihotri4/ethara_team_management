from datetime import date

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.task_repository import TaskRepository
from app.schemas.common import TaskStatus
from app.schemas.dashboard import DashboardSummary, TasksPerUser
from app.schemas.task import TaskResponse


class DashboardService:
    @staticmethod
    def get_summary(db: Session, current_user: User) -> DashboardSummary:
        scoped_user_id = None if current_user.role == "admin" else current_user.id
        today = date.today()
        raw_status_counts = TaskRepository.status_counts(db, scoped_user_id)
        status_counts = {status.value: raw_status_counts.get(status.value, 0) for status in TaskStatus}

        return DashboardSummary(
            total_tasks=TaskRepository.total_tasks(db, scoped_user_id),
            overdue_tasks=TaskRepository.overdue_tasks(db, today, scoped_user_id),
            status_counts=status_counts,
            tasks_per_user=[
                TasksPerUser(
                    user_id=user_id,
                    name=name,
                    email=email,
                    total_tasks=total_tasks,
                    done_tasks=done_tasks or 0,
                )
                for user_id, name, email, total_tasks, done_tasks in TaskRepository.tasks_per_user(db, scoped_user_id)
            ],
            recent_overdue=[
                TaskResponse.model_validate(task)
                for task in TaskRepository.recent_overdue(db, today, scoped_user_id)
            ],
        )

