"""Business logic for projects."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Project
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.exceptions import ConflictError, NotFoundError


def _ensure_unique_name(db: Session, name: str, exclude_id: int | None = None) -> None:
    stmt = select(Project.id).where(Project.name == name)
    if exclude_id is not None:
        stmt = stmt.where(Project.id != exclude_id)
    if db.scalar(stmt) is not None:
        raise ConflictError(f"Project named '{name}' already exists")


def list_projects(db: Session, *, limit: int = 100, offset: int = 0) -> list[Project]:
    stmt = select(Project).order_by(Project.id).limit(limit).offset(offset)
    return list(db.scalars(stmt))


def get_project(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError("Project", project_id)
    return project


def create_project(db: Session, data: ProjectCreate) -> Project:
    _ensure_unique_name(db, data.name)
    project = Project(**data.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project_id: int, data: ProjectUpdate) -> Project:
    project = get_project(db, project_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("name") is not None:
        _ensure_unique_name(db, changes["name"], exclude_id=project_id)
    for field, value in changes.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    project = get_project(db, project_id)
    db.delete(project)
    db.commit()
