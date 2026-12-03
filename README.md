# Task Manager API

A small FastAPI service for managing tasks and projects, backed by SQLAlchemy 2 and SQLite.

## Layout

```
app/
  main.py        # FastAPI app factory, exception handlers, router wiring
  config.py      # Settings from environment variables
  db/            # SQLAlchemy base, models, engine/session + get_db dependency
  schemas/       # Pydantic request/response models
  services/      # Business logic (no HTTP concerns) + domain exceptions
  routers/       # HTTP endpoints (health, projects, tasks)
tests/           # pytest suite (in-memory SQLite per test)
```

## Setup

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

If your machine blocks the `uvicorn` launcher executable (for example, Windows
Application Control or Smart App Control), run it through Python instead:
`python -m uvicorn app.main:app --reload`.

Tables are created automatically on startup. Interactive docs are at
http://127.0.0.1:8000/docs.

| Variable       | Default                | Description             |
|----------------|------------------------|-------------------------|
| `DATABASE_URL` | `sqlite:///./tasks.db` | SQLAlchemy database URL |
| `APP_NAME`     | `Task Manager`         | Title shown in the docs |

## API

| Method | Path                   | Description                                                        |
|--------|------------------------|--------------------------------------------------------------------|
| GET    | `/health`              | Liveness + DB check                                                |
| GET    | `/projects`            | List projects (`limit`, `offset`)                                  |
| POST   | `/projects`            | Create a project (names are unique → 409 on duplicate)             |
| GET    | `/projects/{id}`       | Get a project                                                      |
| PATCH  | `/projects/{id}`       | Partially update a project                                         |
| DELETE | `/projects/{id}`       | Delete a project **and its tasks**                                 |
| GET    | `/projects/{id}/tasks` | List a project's tasks                                             |
| GET    | `/tasks`               | List tasks; filter by `status`, `project_id`, `priority`; paginate |
| POST   | `/tasks`               | Create a task                                                      |
| GET    | `/tasks/{id}`          | Get a task                                                         |
| PATCH  | `/tasks/{id}`          | Partially update a task                                            |
| POST   | `/tasks/{id}/complete` | Mark a task as `done`                                              |
| DELETE | `/tasks/{id}`          | Delete a task                                                      |

A task has `title`, `description`, `status` (`todo` | `in_progress` | `done`),
`priority` (1 = highest … 5 = lowest, default 3), `due_date` and an optional
`project_id`. Tasks are listed by priority, then by id.

Example:

```bash
curl -X POST localhost:8000/projects -H "Content-Type: application/json" -d '{"name": "Home"}'
curl -X POST localhost:8000/tasks -H "Content-Type: application/json" \
     -d '{"title": "Water plants", "priority": 2, "project_id": 1}'
curl "localhost:8000/tasks?status=todo"
```

## Errors

| Status | When                                                 |
|--------|------------------------------------------------------|
| 400    | Business-rule violation (e.g. setting `title: null`) |
| 404    | Task or project not found                            |
| 409    | Duplicate project name                               |
| 422    | Request validation failed                            |

## Tests

```bash
pytest
```

Each test runs against its own in-memory SQLite database, so the suite never
touches `tasks.db`.
