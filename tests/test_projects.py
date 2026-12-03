def test_create_and_get_project(client):
    resp = client.post("/projects", json={"name": "Work"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "Work"
    assert body["description"] is None

    resp = client.get(f"/projects/{body['id']}")
    assert resp.status_code == 200
    assert resp.json() == body


def test_duplicate_project_name_conflicts(client, project):
    resp = client.post("/projects", json={"name": project["name"]})
    assert resp.status_code == 409


def test_list_projects(client):
    for name in ("A", "B", "C"):
        client.post("/projects", json={"name": name})
    resp = client.get("/projects", params={"limit": 2})
    assert [p["name"] for p in resp.json()] == ["A", "B"]


def test_update_project(client, project):
    resp = client.patch(f"/projects/{project['id']}", json={"description": "Updated"})
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated"
    assert resp.json()["name"] == project["name"]


def test_get_missing_project_returns_404(client):
    resp = client.get("/projects/999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Project 999 not found"


def test_delete_project_cascades_to_tasks(client, project):
    task = client.post("/tasks", json={"title": "Dishes", "project_id": project["id"]}).json()
    assert client.delete(f"/projects/{project['id']}").status_code == 204
    assert client.get(f"/projects/{project['id']}").status_code == 404
    assert client.get(f"/tasks/{task['id']}").status_code == 404


def test_list_project_tasks(client, project):
    client.post("/tasks", json={"title": "In project", "project_id": project["id"]})
    client.post("/tasks", json={"title": "Loose"})
    resp = client.get(f"/projects/{project['id']}/tasks")
    assert resp.status_code == 200
    assert [t["title"] for t in resp.json()] == ["In project"]


def test_empty_project_name_rejected(client):
    assert client.post("/projects", json={"name": ""}).status_code == 422
