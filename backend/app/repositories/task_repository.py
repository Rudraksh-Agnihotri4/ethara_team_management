from datetime import date

from sqlalchemy import case, func
from sqlalchemy.orm import Session, selectinload

from app.models.task import Task
from app.models.user import User


class TaskRepository:
    @staticmethod
    def create_task(
        db: Session,
        project_id: int,
        title: str,
        description: str | None,
        due_date: date,
        priority: str,
        assignee_id: int,
        created_by_id: int,
    ) -> Task:
        task = Task(
            project_id=project_id,
            title=title.strip(),
            description=description,
            due_date=due_date,
            priority=priority,
            assignee_id=assignee_id,
            created_by_id=created_by_id,
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> Task | None:
        return (
            db.query(Task)
            .options(selectinload(Task.assignee))
            .filter(Task.id == task_id)
            .first()
        )

    @staticmethod
    def list_all(db: Session, project_id: int | None = None) -> list[Task]:
        query = db.query(Task).options(selectinload(Task.assignee))
        if project_id:
            query = query.filter(Task.project_id == project_id)
        return query.order_by(Task.due_date.asc(), Task.created_at.desc()).all()

    @staticmethod
    def list_assigned(db: Session, user_id: int, project_id: int | None = None) -> list[Task]:
        query = db.query(Task).options(selectinload(Task.assignee)).filter(Task.assignee_id == user_id)
        if project_id:
            query = query.filter(Task.project_id == project_id)
        return query.order_by(Task.due_date.asc(), Task.created_at.desc()).all()

    @staticmethod
    def update_task(db: Session, task: Task, updates: dict) -> Task:
        for key, value in updates.items():
            setattr(task, key, value)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def delete_task(db: Session, task: Task) -> None:
        db.delete(task)
        db.commit()

    @staticmethod
    def total_tasks(db: Session, user_id: int | None = None) -> int:
        query = db.query(Task)
        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        return query.count()

    @staticmethod
    def overdue_tasks(db: Session, today: date, user_id: int | None = None) -> int:
        query = db.query(Task).filter(Task.due_date < today, Task.status != "done")
        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        return query.count()

    @staticmethod
    def status_counts(db: Session, user_id: int | None = None) -> dict[str, int]:
        query = db.query(Task.status, func.count(Task.id)).group_by(Task.status)
        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        return dict(query.all())

    @staticmethod
    def tasks_per_user(db: Session, user_id: int | None = None) -> list[tuple[int, str, str, int, int]]:
        done_count = func.sum(case((Task.status == "done", 1), else_=0))
        query = (
            db.query(User.id, User.name, User.email, func.count(Task.id), done_count)
            .join(Task, Task.assignee_id == User.id)
            .group_by(User.id, User.name, User.email)
            .order_by(func.count(Task.id).desc(), User.name.asc())
        )
        if user_id:
            query = query.filter(User.id == user_id)
        return query.all()

    @staticmethod
    def recent_overdue(db: Session, today: date, user_id: int | None = None, limit: int = 5) -> list[Task]:
        query = (
            db.query(Task)
            .options(selectinload(Task.assignee))
            .filter(Task.due_date < today, Task.status != "done")
        )
        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        return query.order_by(Task.due_date.asc()).limit(limit).all()

