"""Business logic for tasks."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Project, Task, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.exceptions import NotFoundError, ServiceError


def _ensure_project_exists(db: Session, project_id: int | None) -> None:
    if project_id is not None and db.get(Project, project_id) is None:
        raise NotFoundError("Project", project_id)


def list_tasks(
    db: Session,
    *,
    status: TaskStatus | None = None,
    project_id: int | None = None,
    priority: int | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Task]:
    stmt = select(Task)
    if status is not None:
        stmt = stmt.where(Task.status == status)
    if project_id is not None:
        stmt = stmt.where(Task.project_id == project_id)
    if priority is not None:
        stmt = stmt.where(Task.priority == priority)
    stmt = stmt.order_by(Task.priority, Task.id).limit(limit).offset(offset)
    return list(db.scalars(stmt))


def get_task(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise NotFoundError("Task", task_id)
    return task


def create_task(db: Session, data: TaskCreate) -> Task:
    _ensure_project_exists(db, data.project_id)
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task_id: int, data: TaskUpdate) -> Task:
    task = get_task(db, task_id)
    changes = data.model_dump(exclude_unset=True)
    for required in ("title", "status", "priority"):
        if required in changes and changes[required] is None:
            raise ServiceError(f"'{required}' cannot be null")
    if "project_id" in changes:
        _ensure_project_exists(db, changes["project_id"])
    for field, value in changes.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def complete_task(db: Session, task_id: int) -> Task:
    task = get_task(db, task_id)
    task.status = TaskStatus.done
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> None:
    task = get_task(db, task_id)
    db.delete(task)
    db.commit()
