from datetime import date, timedelta

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.project import Project, ProjectMember
from app.models.task import Task
from app.models.user import User


ADMIN_EMAIL = "rudrakshagnihotri45@gmail.com"
ADMIN_PASSWORD = "RudrakshAgnihotri"


def reset_demo_data() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    today = date.today()

    try:
        db.query(Task).delete()
        db.query(ProjectMember).delete()
        db.query(Project).delete()
        db.query(User).delete()
        db.commit()

        admin = User(
            name="Rudraksh Agnihotri",
            email=ADMIN_EMAIL,
            hashed_password=hash_password(ADMIN_PASSWORD),
            role="admin",
        )
        members = [
            User(name="Ridim", email="ridim@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Rahul", email="rahul@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Abhishek", email="abhishek@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Aarohi", email="aarohi@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Avinash", email="avinash@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Karan", email="karan@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Himanshu", email="himanshu@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Devyansh", email="devyansh@example.com", hashed_password=hash_password("Password123"), role="member"),
            User(name="Pratham", email="pratham@example.com", hashed_password=hash_password("Password123"), role="member"),
        ]
        users = [admin, *members]
        db.add_all(users)
        db.flush()

        projects = [
            Project(
                name="Core Platform V2",
                description="Authentication, onboarding, and platform reliability improvements for enterprise teams.",
                created_by_id=admin.id,
            ),
            Project(
                name="Q4 Marketing Campaign",
                description="Launch planning, design assets, and approvals for the next product campaign.",
                created_by_id=admin.id,
            ),
            Project(
                name="Design System 2.0",
                description="Reusable UI patterns, accessibility updates, and component documentation.",
                created_by_id=admin.id,
            ),
            Project(
                name="Infrastructure Migration",
                description="Database migration, CI hardening, monitoring, and deployment readiness.",
                created_by_id=admin.id,
            ),
            Project(
                name="Client Success Portal",
                description="Customer-facing workflows, support handoff, and account health dashboard.",
                created_by_id=admin.id,
            ),
        ]
        db.add_all(projects)
        db.flush()

        project_member_map = {
            "Core Platform V2": [admin, members[0], members[1], members[3], members[5], members[7]],
            "Q4 Marketing Campaign": [admin, members[0], members[2], members[4], members[6], members[8]],
            "Design System 2.0": [admin, members[1], members[2], members[4], members[6], members[8]],
            "Infrastructure Migration": [admin, members[1], members[3], members[5], members[7]],
            "Client Success Portal": [admin, members[0], members[2], members[3], members[4], members[8]],
        }
        for project in projects:
            for user in project_member_map[project.name]:
                db.add(ProjectMember(project_id=project.id, user_id=user.id, added_by_id=admin.id))
        db.flush()

        by_project = {project.name: project for project in projects}
        by_name = {user.name: user for user in users}

        tasks = [
            ("Core Platform V2", "Implement OAuth2 Authentication", "Integrate OAuth2 login and token refresh for enterprise SSO readiness.", -3, "high", "in_progress", "Ridim"),
            ("Core Platform V2", "Update User Onboarding Copy", "Revise welcome emails and activation steps for new team members.", 8, "low", "todo", "Aarohi"),
            ("Core Platform V2", "Create Role Permission Matrix", "Document admin and member permissions across projects, tasks, and team access.", 3, "medium", "done", "Rahul"),
            ("Core Platform V2", "Review Session Expiry Rules", "Align JWT expiry and frontend logout handling with product policy.", 1, "medium", "todo", "Karan"),
            ("Core Platform V2", "Harden Password Validation", "Add QA checklist for signup and login validation edge cases.", -1, "high", "todo", "Devyansh"),
            ("Q4 Marketing Campaign", "Finalize Q3 Security Audit Report", "Prepare executive summary and collect sign-off from stakeholders.", -2, "high", "todo", "Ridim"),
            ("Q4 Marketing Campaign", "Campaign Landing Page Brief", "Create content structure and asset requirements for the launch page.", 6, "medium", "in_progress", "Avinash"),
            ("Q4 Marketing Campaign", "Approve Social Calendar", "Review LinkedIn, email, and community launch schedule.", 10, "low", "todo", "Himanshu"),
            ("Q4 Marketing Campaign", "Design Ad Variants", "Produce three creative routes for paid campaign testing.", 4, "medium", "done", "Abhishek"),
            ("Design System 2.0", "Design System Audit", "Review all current UI components against accessibility and reuse guidelines.", 5, "medium", "in_progress", "Rahul"),
            ("Design System 2.0", "Button Component States", "Finalize hover, active, disabled, and loading states for primary controls.", 2, "medium", "done", "Abhishek"),
            ("Design System 2.0", "Table Density Guidelines", "Define compact and comfortable table variants for dashboard screens.", 9, "low", "todo", "Pratham"),
            ("Design System 2.0", "Modal Interaction Review", "Validate task detail modal behavior for keyboard and screen reader users.", -4, "high", "in_progress", "Himanshu"),
            ("Infrastructure Migration", "Deploy Database Migration v2.1", "Prepare migration checklist and rollback plan for production deployment.", -1, "high", "in_progress", "Aarohi"),
            ("Infrastructure Migration", "Add Railway Environment Audit", "Verify service variables, frontend origin, and database URL configuration.", 1, "high", "todo", "Karan"),
            ("Infrastructure Migration", "CI Pipeline Cleanup", "Remove stale jobs and document backend/frontend build commands.", 7, "medium", "done", "Rahul"),
            ("Infrastructure Migration", "Monitoring Dashboard Setup", "Track API latency, error rates, and deployment health.", 12, "medium", "todo", "Devyansh"),
            ("Client Success Portal", "Review Enterprise Client Proposal", "Validate account workflow, permissions, and project rollout timeline.", -5, "high", "todo", "Abhishek"),
            ("Client Success Portal", "Support Handoff Checklist", "Create task checklist for support and customer success teams.", 4, "medium", "in_progress", "Avinash"),
            ("Client Success Portal", "Account Health Metrics", "Define status indicators for overdue tasks and project engagement.", 11, "medium", "todo", "Ridim"),
            ("Client Success Portal", "Customer Feedback Import", "Add sample workflow for turning customer feedback into tasks.", 14, "low", "done", "Aarohi"),
            ("Core Platform V2", "API Error Message Polish", "Normalize validation and permission error copy across backend responses.", 6, "low", "todo", "Devyansh"),
            ("Q4 Marketing Campaign", "Legal Approval Follow-up", "Track open legal comments and assign final review owner.", -1, "high", "todo", "Pratham"),
            ("Design System 2.0", "Icon Usage Guidelines", "Document how action icons should be used in dense toolbars.", 13, "low", "todo", "Pratham"),
            ("Infrastructure Migration", "PostgreSQL Backup Review", "Confirm backup frequency and restore notes before Railway deployment.", 3, "medium", "in_progress", "Karan"),
        ]

        for project_name, title, description, offset, priority, status, assignee_name in tasks:
            db.add(
                Task(
                    project_id=by_project[project_name].id,
                    title=title,
                    description=description,
                    due_date=today + timedelta(days=offset),
                    priority=priority,
                    status=status,
                    assignee_id=by_name[assignee_name].id,
                    created_by_id=admin.id,
                )
            )

        db.commit()
    finally:
        db.close()


def seed_demo_data_if_missing() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        admin = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if admin and db.query(Project).filter(Project.created_by_id == admin.id).count() > 0:
            return
    finally:
        db.close()

    reset_demo_data()


if __name__ == "__main__":
    reset_demo_data()
    print(f"Seeded demo data. Admin login: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
