def create(client, headers, **fields):
    payload = {"title": "Write README", **fields}
    response = client.post("/tasks", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_task_with_defaults(client, auth_headers):
    task = create(client, auth_headers)
    assert task["status"] == "todo"
    assert task["priority"] == "medium"
    assert task["due_date"] is None


def test_create_task_validates_title(client, auth_headers):
    response = client.post("/tasks", json={"title": ""}, headers=auth_headers)
    assert response.status_code == 422


def test_get_update_delete(client, auth_headers):
    task = create(client, auth_headers, description="draft")

    response = client.patch(
        f"/tasks/{task['id']}", json={"status": "done", "priority": "high"}, headers=auth_headers
    )
    assert response.status_code == 200
    updated = response.json()
    assert updated["status"] == "done"
    assert updated["priority"] == "high"
    assert updated["description"] == "draft"  # untouched fields keep their value

    assert client.get(f"/tasks/{task['id']}", headers=auth_headers).status_code == 200
    assert client.delete(f"/tasks/{task['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/tasks/{task['id']}", headers=auth_headers).status_code == 404


def test_patch_rejects_null_title(client, auth_headers):
    task = create(client, auth_headers)
    response = client.patch(f"/tasks/{task['id']}", json={"title": None}, headers=auth_headers)
    assert response.status_code == 422


def test_users_cannot_see_each_others_tasks(client, auth_headers, other_auth_headers):
    task = create(client, auth_headers)

    assert client.get(f"/tasks/{task['id']}", headers=other_auth_headers).status_code == 404
    assert (
        client.patch(
            f"/tasks/{task['id']}", json={"status": "done"}, headers=other_auth_headers
        ).status_code
        == 404
    )
    assert client.delete(f"/tasks/{task['id']}", headers=other_auth_headers).status_code == 404
    assert client.get("/tasks", headers=other_auth_headers).json()["total"] == 0


def test_list_filters_search_and_pagination(client, auth_headers):
    create(client, auth_headers, title="Buy milk", priority="low")
    create(client, auth_headers, title="Fix login bug", priority="high", status="in_progress")
    create(client, auth_headers, title="Fix CSS", priority="high")

    by_priority = client.get("/tasks?priority=high", headers=auth_headers).json()
    assert by_priority["total"] == 2

    by_status = client.get("/tasks?status=in_progress", headers=auth_headers).json()
    assert [t["title"] for t in by_status["items"]] == ["Fix login bug"]

    search = client.get("/tasks?q=fix", headers=auth_headers).json()
    assert search["total"] == 2

    page = client.get("/tasks?limit=2&offset=2", headers=auth_headers).json()
    assert page["total"] == 3
    assert len(page["items"]) == 1


def test_list_orders_by_due_date_with_undated_last(client, auth_headers):
    create(client, auth_headers, title="No date")
    create(client, auth_headers, title="Later", due_date="2030-05-01")
    create(client, auth_headers, title="Sooner", due_date="2030-01-01")

    titles = [t["title"] for t in client.get("/tasks", headers=auth_headers).json()["items"]]
    assert titles == ["Sooner", "Later", "No date"]
