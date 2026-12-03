import pytest

from app.db.models import TaskStatus
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import ConflictError, NotFoundError, project_service, task_service


def test_task_crud_via_service(db_session):
    task = task_service.create_task(db_session, TaskCreate(title="Service task"))
    assert task.id is not None
    assert task.status is TaskStatus.todo

    updated = task_service.update_task(db_session, task.id, TaskUpdate(status=TaskStatus.done))
    assert updated.status is TaskStatus.done

    task_service.delete_task(db_session, task.id)
    with pytest.raises(NotFoundError):
        task_service.get_task(db_session, task.id)


def test_rename_project_to_existing_name_conflicts(db_session):
    project_service.create_project(db_session, ProjectCreate(name="One"))
    two = project_service.create_project(db_session, ProjectCreate(name="Two"))
    with pytest.raises(ConflictError):
        project_service.update_project(db_session, two.id, ProjectUpdate(name="One"))


def test_rename_project_to_same_name_is_allowed(db_session):
    p = project_service.create_project(db_session, ProjectCreate(name="Same"))
    assert project_service.update_project(db_session, p.id, ProjectUpdate(name="Same")).name == "Same"


def test_move_task_to_missing_project_raises(db_session):
    task = task_service.create_task(db_session, TaskCreate(title="t"))
    with pytest.raises(NotFoundError):
        task_service.update_task(db_session, task.id, TaskUpdate(project_id=123))
