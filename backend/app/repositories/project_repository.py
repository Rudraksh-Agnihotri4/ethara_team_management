from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project, ProjectMember
from app.models.task import Task


class ProjectRepository:
    @staticmethod
    def create_project(db: Session, name: str, description: str | None, created_by_id: int) -> Project:
        project = Project(name=name.strip(), description=description, created_by_id=created_by_id)
        db.add(project)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Project | None:
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def list_all(db: Session) -> list[Project]:
        return db.query(Project).order_by(Project.created_at.desc()).all()

    @staticmethod
    def list_for_user(db: Session, user_id: int) -> list[Project]:
        return (
            db.query(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .filter(ProjectMember.user_id == user_id)
            .order_by(Project.created_at.desc())
            .all()
        )

    @staticmethod
    def add_member(db: Session, project_id: int, user_id: int, added_by_id: int | None) -> ProjectMember:
        membership = ProjectMember(project_id=project_id, user_id=user_id, added_by_id=added_by_id)
        db.add(membership)
        db.commit()
        db.refresh(membership)
        return membership

    @staticmethod
    def get_membership(db: Session, project_id: int, user_id: int) -> ProjectMember | None:
        return (
            db.query(ProjectMember)
            .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
            .first()
        )

    @staticmethod
    def list_members(db: Session, project_id: int) -> list[ProjectMember]:
        return (
            db.query(ProjectMember)
            .options(selectinload(ProjectMember.user))
            .filter(ProjectMember.project_id == project_id)
            .order_by(ProjectMember.joined_at.asc())
            .all()
        )

    @staticmethod
    def remove_member(db: Session, membership: ProjectMember) -> None:
        db.delete(membership)
        db.commit()

    @staticmethod
    def count_members(db: Session, project_id: int) -> int:
        return db.query(ProjectMember).filter(ProjectMember.project_id == project_id).count()

    @staticmethod
    def count_tasks(db: Session, project_id: int) -> int:
        return db.query(Task).filter(Task.project_id == project_id).count()

    @staticmethod
    def counts_for_projects(db: Session, project_ids: list[int]) -> tuple[dict[int, int], dict[int, int]]:
        if not project_ids:
            return {}, {}

        member_rows = (
            db.query(ProjectMember.project_id, func.count(ProjectMember.id))
            .filter(ProjectMember.project_id.in_(project_ids))
            .group_by(ProjectMember.project_id)
            .all()
        )
        task_rows = (
            db.query(Task.project_id, func.count(Task.id))
            .filter(Task.project_id.in_(project_ids))
            .group_by(Task.project_id)
            .all()
        )
        return dict(member_rows), dict(task_rows)

