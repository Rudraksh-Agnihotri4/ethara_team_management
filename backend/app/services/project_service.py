from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.repositories.user_repository import UserRepository
from app.schemas.project import ProjectCreate, ProjectMemberAdd, ProjectMemberResponse, ProjectResponse


class ProjectService:
    @staticmethod
    def _require_admin(user: User) -> None:
        if user.role != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

    @staticmethod
    def _project_or_404(db: Session, project_id: int) -> Project:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
        return project

    @staticmethod
    def _ensure_project_access(db: Session, project: Project, user: User) -> None:
        if user.role == "admin":
            return
        membership = ProjectRepository.get_membership(db, project.id, user.id)
        if membership is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Project access denied")

    @staticmethod
    def _with_counts(db: Session, project: Project) -> ProjectResponse:
        response = ProjectResponse.model_validate(project)
        return response.model_copy(
            update={
                "member_count": ProjectRepository.count_members(db, project.id),
                "task_count": ProjectRepository.count_tasks(db, project.id),
            }
        )

    @staticmethod
    def _list_with_counts(db: Session, projects: list[Project]) -> list[ProjectResponse]:
        project_ids = [project.id for project in projects]
        member_counts, task_counts = ProjectRepository.counts_for_projects(db, project_ids)
        responses = []
        for project in projects:
            response = ProjectResponse.model_validate(project)
            responses.append(
                response.model_copy(
                    update={
                        "member_count": member_counts.get(project.id, 0),
                        "task_count": task_counts.get(project.id, 0),
                    }
                )
            )
        return responses

    @staticmethod
    def create_project(db: Session, payload: ProjectCreate, current_user: User) -> ProjectResponse:
        ProjectService._require_admin(current_user)
        project = ProjectRepository.create_project(
            db=db,
            name=payload.name,
            description=payload.description,
            created_by_id=current_user.id,
        )
        ProjectRepository.add_member(db, project.id, current_user.id, current_user.id)
        return ProjectService._with_counts(db, project)

    @staticmethod
    def list_projects(db: Session, current_user: User) -> list[ProjectResponse]:
        if current_user.role == "admin":
            projects = ProjectRepository.list_all(db)
        else:
            projects = ProjectRepository.list_for_user(db, current_user.id)
        return ProjectService._list_with_counts(db, projects)

    @staticmethod
    def get_project(db: Session, project_id: int, current_user: User) -> ProjectResponse:
        project = ProjectService._project_or_404(db, project_id)
        ProjectService._ensure_project_access(db, project, current_user)
        return ProjectService._with_counts(db, project)

    @staticmethod
    def add_member(
        db: Session,
        project_id: int,
        payload: ProjectMemberAdd,
        current_user: User,
    ) -> ProjectMemberResponse:
        ProjectService._require_admin(current_user)
        project = ProjectService._project_or_404(db, project_id)
        user = UserRepository.get_by_email(db, payload.email)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registered user not found")

        try:
            membership = ProjectRepository.add_member(db, project.id, user.id, current_user.id)
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User is already a project member",
            ) from None
        return ProjectMemberResponse.model_validate(membership)

    @staticmethod
    def list_members(db: Session, project_id: int, current_user: User) -> list[ProjectMemberResponse]:
        project = ProjectService._project_or_404(db, project_id)
        ProjectService._ensure_project_access(db, project, current_user)
        return [ProjectMemberResponse.model_validate(member) for member in ProjectRepository.list_members(db, project.id)]

    @staticmethod
    def remove_member(db: Session, project_id: int, user_id: int, current_user: User) -> None:
        ProjectService._require_admin(current_user)
        project = ProjectService._project_or_404(db, project_id)
        if project.created_by_id == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project creator cannot be removed",
            )
        membership = ProjectRepository.get_membership(db, project.id, user_id)
        if membership is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project member not found")
        ProjectRepository.remove_member(db, membership)

