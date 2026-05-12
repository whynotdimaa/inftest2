from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import TaskNotFoundException
from app.models.task import TaskStatus
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.task_service import TaskService


def make_service(session: AsyncSession) -> TaskService:
    return TaskService(TaskRepository(session))


@pytest.mark.asyncio
async def test_create_and_get(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(TaskCreate(title="Unit test task"))
    fetched = await service.get_task(task.id)
    assert fetched.title == "Unit test task"
    assert fetched.status == "pending"


@pytest.mark.asyncio
async def test_create_with_email(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(
        TaskCreate(title="Email task", assignee_email="test@example.com")
    )
    assert task.assignee_email == "test@example.com"


@pytest.mark.asyncio
async def test_update_partial(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(TaskCreate(title="Original"))
    updated = await service.update_task(task.id, TaskUpdate(title="Updated"))
    assert updated.title == "Updated"
    assert updated.description is None


@pytest.mark.asyncio
async def test_complete_task_sends_email(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(
        TaskCreate(title="To complete", assignee_email="notify@example.com")
    )

    with patch(
        "app.services.task_service.EmailService.send_task_completed",
        new_callable=AsyncMock,
    ) as mock_send:
        completed = await service.complete_task(task.id)
        mock_send.assert_awaited_once_with(
            to="notify@example.com",
            task_id=task.id,
            task_title="To complete",
        )

    assert completed.status == "completed"


@pytest.mark.asyncio
async def test_complete_task_no_email_without_assignee(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(TaskCreate(title="No email"))

    with patch(
        "app.services.task_service.EmailService.send_task_completed",
        new_callable=AsyncMock,
    ) as mock_send:
        await service.complete_task(task.id)
        mock_send.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_task_raises_after(session: AsyncSession):
    service = make_service(session)
    task = await service.create_task(TaskCreate(title="To delete"))
    await service.delete_task(task.id)
    with pytest.raises(TaskNotFoundException):
        await service.get_task(task.id)


@pytest.mark.asyncio
async def test_get_tasks_filter(session: AsyncSession):
    service = make_service(session)
    t1 = await service.create_task(TaskCreate(title="Pending"))
    await service.create_task(TaskCreate(title="Also pending"))

    with patch("app.services.task_service.EmailService.send_task_completed", new_callable=AsyncMock):
        await service.complete_task(t1.id)

    result = await service.get_tasks(status=TaskStatus.completed, page=1, size=20)
    assert result.total == 1
    assert result.items[0].status == "completed"
