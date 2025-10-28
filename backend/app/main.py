from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .core.database import Base, engine
from .routers import assignments, auth, classrooms, courses, metrics, notifications, submissions, users, import_export, feedback, grades

settings = get_settings()

app = FastAPI(title=settings.project_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = settings.api_v1_prefix

app.include_router(auth.router, prefix=api_prefix)
app.include_router(classrooms.router, prefix=api_prefix)
app.include_router(courses.router, prefix=api_prefix)
app.include_router(assignments.router, prefix=api_prefix)
app.include_router(submissions.router, prefix=api_prefix)
app.include_router(users.router, prefix=api_prefix)
app.include_router(notifications.router, prefix=api_prefix)
app.include_router(metrics.router, prefix=api_prefix)
app.include_router(import_export.router, prefix=api_prefix)
app.include_router(feedback.router, prefix=api_prefix)
app.include_router(grades.router, prefix=api_prefix)


@app.on_event("startup")
def ensure_database_tables() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}
