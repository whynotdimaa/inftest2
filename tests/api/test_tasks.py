import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient):
    response = await client.post("/api/v1/tasks", json={"title": "Test task"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test task"
    assert data["status"] == "pending"
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_create_task_with_email(client: AsyncClient):
    response = await client.post(
        "/api/v1/tasks",
        json={"title": "Task with email", "assignee_email": "user@example.com"},
    )
    assert response.status_code == 201
    assert response.json()["assignee_email"] == "user@example.com"


@pytest.mark.asyncio
async def test_create_task_invalid_email(client: AsyncClient):
    response = await client.post(
        "/api/v1/tasks",
        json={"title": "Bad email", "assignee_email": "not-an-email"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_task_missing_title(client: AsyncClient):
    response = await client.post("/api/v1/tasks", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_task(client: AsyncClient):
    created = (await client.post("/api/v1/tasks", json={"title": "Get me"})).json()
    response = await client.get(f"/api/v1/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


@pytest.mark.asyncio
async def test_get_task_not_found(client: AsyncClient):
    response = await client.get("/api/v1/tasks/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_tasks_pagination(client: AsyncClient):
    for i in range(5):
        await client.post("/api/v1/tasks", json={"title": f"Task {i}"})

    response = await client.get("/api/v1/tasks?page=1&size=3")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["items"]) == 3
    assert data["pages"] == 2


@pytest.mark.asyncio
async def test_filter_by_status(client: AsyncClient):
    created = (await client.post("/api/v1/tasks", json={"title": "Done task"})).json()
    await client.patch(f"/api/v1/tasks/{created['id']}/complete")
    await client.post("/api/v1/tasks", json={"title": "Pending task"})

    response = await client.get("/api/v1/tasks?status=completed")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "completed"


@pytest.mark.asyncio
async def test_update_task(client: AsyncClient):
    created = (await client.post("/api/v1/tasks", json={"title": "Old title"})).json()
    response = await client.patch(
        f"/api/v1/tasks/{created['id']}", json={"title": "New title"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "New title"


@pytest.mark.asyncio
async def test_complete_task(client: AsyncClient):
    created = (await client.post("/api/v1/tasks", json={"title": "To complete"})).json()
    response = await client.patch(f"/api/v1/tasks/{created['id']}/complete")
    assert response.status_code == 200
    assert response.json()["status"] == "completed"


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient):
    created = (await client.post("/api/v1/tasks", json={"title": "To delete"})).json()
    response = await client.delete(f"/api/v1/tasks/{created['id']}")
    assert response.status_code == 204

    response = await client.get(f"/api/v1/tasks/{created['id']}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_task_not_found(client: AsyncClient):
    response = await client.delete("/api/v1/tasks/99999")
    assert response.status_code == 404
