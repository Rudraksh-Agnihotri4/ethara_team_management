from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas.task import TaskCreate, TaskResponse, TaskStatusUpdate, TaskUpdate


class TaskService:
    @staticmethod
    def _require_admin(user: User) -> None:
        if user.role != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

    @staticmethod
    def _task_or_404(db: Session, task_id: int) -> Task:
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return task

    @staticmethod
    def _ensure_visible(task: Task, user: User) -> None:
        if user.role == "admin":
            return
        if task.assignee_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Task access denied")

    @staticmethod
    def _ensure_project_member(db: Session, project_id: int, assignee_id: int) -> None:
        if UserRepository.get_by_id(db, assignee_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee not found")
        if ProjectRepository.get_membership(db, project_id, assignee_id) is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be a project member",
            )

    @staticmethod
    def create_task(db: Session, project_id: int, payload: TaskCreate, current_user: User) -> TaskResponse:
        TaskService._require_admin(current_user)
        if ProjectRepository.get_by_id(db, project_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
        TaskService._ensure_project_member(db, project_id, payload.assignee_id)

        task = TaskRepository.create_task(
            db=db,
            project_id=project_id,
            title=payload.title,
            description=payload.description,
            due_date=payload.due_date,
            priority=payload.priority.value,
            assignee_id=payload.assignee_id,
            created_by_id=current_user.id,
        )
        return TaskResponse.model_validate(TaskRepository.get_by_id(db, task.id))

    @staticmethod
    def list_tasks(db: Session, current_user: User, project_id: int | None = None) -> list[TaskResponse]:
        if project_id and ProjectRepository.get_by_id(db, project_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

        if current_user.role == "admin":
            tasks = TaskRepository.list_all(db, project_id)
        else:
            tasks = TaskRepository.list_assigned(db, current_user.id, project_id)
        return [TaskResponse.model_validate(task) for task in tasks]

    @staticmethod
    def get_task(db: Session, task_id: int, current_user: User) -> TaskResponse:
        task = TaskService._task_or_404(db, task_id)
        TaskService._ensure_visible(task, current_user)
        return TaskResponse.model_validate(task)

    @staticmethod
    def update_task(db: Session, task_id: int, payload: TaskUpdate, current_user: User) -> TaskResponse:
        TaskService._require_admin(current_user)
        task = TaskService._task_or_404(db, task_id)
        updates = {
            key: value
            for key, value in payload.model_dump(exclude_unset=True).items()
            if value is not None or key == "description"
        }

        if "assignee_id" in updates:
            TaskService._ensure_project_member(db, task.project_id, updates["assignee_id"])
        if "priority" in updates and updates["priority"] is not None:
            updates["priority"] = updates["priority"].value
        if "status" in updates and updates["status"] is not None:
            updates["status"] = updates["status"].value

        updated = TaskRepository.update_task(db, task, updates)
        return TaskResponse.model_validate(TaskRepository.get_by_id(db, updated.id))

    @staticmethod
    def update_status(
        db: Session,
        task_id: int,
        payload: TaskStatusUpdate,
        current_user: User,
    ) -> TaskResponse:
        task = TaskService._task_or_404(db, task_id)
        TaskService._ensure_visible(task, current_user)
        updated = TaskRepository.update_task(db, task, {"status": payload.status.value})
        return TaskResponse.model_validate(TaskRepository.get_by_id(db, updated.id))

    @staticmethod
    def delete_task(db: Session, task_id: int, current_user: User) -> None:
        TaskService._require_admin(current_user)
        task = TaskService._task_or_404(db, task_id)
        TaskRepository.delete_task(db, task)
