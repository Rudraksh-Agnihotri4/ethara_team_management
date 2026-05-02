from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import auth_controller, dashboard_controller, project_controller, task_controller
from app.core.config import get_settings
from app.seed_demo import seed_demo_data_if_missing


settings = get_settings()


app = FastAPI(
    title="TaskFlow Team Management API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.frontend_origin.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_controller.router)
app.include_router(project_controller.router)
app.include_router(task_controller.router)
app.include_router(task_controller.project_task_router)
app.include_router(dashboard_controller.router)


@app.on_event("startup")
def seed_demo_account():
    seed_demo_data_if_missing()


@app.get("/health")
def health_check():
    return {"status": "ok"}
