from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.models import TaskStatus
from app.db.session import get_db
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])

DB = Annotated[Session, Depends(get_db)]


@router.get("", response_model=list[TaskRead])
def list_tasks(
    db: DB,
    status_: Annotated[TaskStatus | None, Query(alias="status")] = None,
    project_id: int | None = None,
    priority: Annotated[int | None, Query(ge=1, le=5)] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return task_service.list_tasks(
        db, status=status_, project_id=project_id, priority=priority, limit=limit, offset=offset
    )


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: DB):
    return task_service.create_task(db, payload)


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: DB):
    return task_service.get_task(db, task_id)


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(task_id: int, payload: TaskUpdate, db: DB):
    return task_service.update_task(db, task_id, payload)


@router.post("/{task_id}/complete", response_model=TaskRead)
def complete_task(task_id: int, db: DB):
    return task_service.complete_task(db, task_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DB) -> Response:
    task_service.delete_task(db, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
