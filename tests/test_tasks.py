def test_create_task_defaults(client):
    resp = client.post("/tasks", json={"title": "Write README"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "todo"
    assert body["priority"] == 3
    assert body["project_id"] is None
    assert body["due_date"] is None


def test_create_task_with_all_fields(client, project):
    payload = {
        "title": "Ship v1",
        "description": "Release it",
        "status": "in_progress",
        "priority": 1,
        "due_date": "2027-01-15",
        "project_id": project["id"],
    }
    body = client.post("/tasks", json=payload).json()
    for key, value in payload.items():
        assert body[key] == value


def test_create_task_unknown_project_returns_404(client):
    resp = client.post("/tasks", json={"title": "x", "project_id": 42})
    assert resp.status_code == 404


def test_validation_errors(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422
    assert client.post("/tasks", json={"title": "x", "priority": 9}).status_code == 422
    assert client.post("/tasks", json={"title": "x", "status": "nope"}).status_code == 422


def test_list_and_filter_tasks(client, project):
    client.post("/tasks", json={"title": "low", "priority": 5})
    client.post("/tasks", json={"title": "high", "priority": 1, "project_id": project["id"]})
    client.post("/tasks", json={"title": "done", "status": "done"})

    titles = [t["title"] for t in client.get("/tasks").json()]
    assert titles == ["high", "done", "low"]  # ordered by priority, then id

    assert [t["title"] for t in client.get("/tasks", params={"status": "done"}).json()] == ["done"]
    by_project = client.get("/tasks", params={"project_id": project["id"]}).json()
    assert [t["title"] for t in by_project] == ["high"]
    assert [t["title"] for t in client.get("/tasks", params={"priority": 5}).json()] == ["low"]


def test_update_task(client):
    task = client.post("/tasks", json={"title": "Old"}).json()
    resp = client.patch(f"/tasks/{task['id']}", json={"title": "New", "priority": 2})
    assert resp.status_code == 200
    assert resp.json()["title"] == "New"
    assert resp.json()["priority"] == 2
    assert resp.json()["status"] == "todo"


def test_update_task_null_title_rejected(client):
    task = client.post("/tasks", json={"title": "Keep"}).json()
    resp = client.patch(f"/tasks/{task['id']}", json={"title": None})
    assert resp.status_code == 400


def test_complete_task(client):
    task = client.post("/tasks", json={"title": "Finish"}).json()
    resp = client.post(f"/tasks/{task['id']}/complete")
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_delete_task(client):
    task = client.post("/tasks", json={"title": "Temp"}).json()
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
    assert client.get(f"/tasks/{task['id']}").status_code == 404
    assert client.delete(f"/tasks/{task['id']}").status_code == 404
