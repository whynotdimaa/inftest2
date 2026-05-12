from app.core.exceptions import TaskNotFoundException
from app.models.task import Task, TaskStatus
from app.repositories.task_repository import TaskRepository
from app.schemas.common import PaginatedResponse
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services.email_service import EmailService


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    async def get_tasks(
        self,
        status: TaskStatus | None,
        page: int,
        size: int,
    ) -> PaginatedResponse[TaskResponse]:
        tasks, total = await self.repository.get_paginated(status, page, size)
        items = [TaskResponse.model_validate(t) for t in tasks]
        return PaginatedResponse.create(items=items, total=total, page=page, size=size)

    async def get_task(self, task_id: int) -> TaskResponse:
        task = await self._get_or_404(task_id)
        return TaskResponse.model_validate(task)

    async def create_task(self, data: TaskCreate) -> TaskResponse:
        task = await self.repository.create(
            title=data.title,
            description=data.description,
            assignee_email=data.assignee_email,
            due_date=data.due_date,
        )
        return TaskResponse.model_validate(task)

    async def update_task(self, task_id: int, data: TaskUpdate) -> TaskResponse:
        task = await self._get_or_404(task_id)
        updates = data.model_dump(exclude_unset=True)
        task = await self.repository.update(task, **updates)
        return TaskResponse.model_validate(task)

    async def complete_task(self, task_id: int) -> TaskResponse:
        task = await self._get_or_404(task_id)
        task = await self.repository.update(task, status=TaskStatus.completed)

        # Send completion email if assignee is set
        if task.assignee_email:
            await EmailService.send_task_completed(
                to=task.assignee_email,
                task_id=task.id,
                task_title=task.title,
            )

        return TaskResponse.model_validate(task)

    async def delete_task(self, task_id: int) -> None:
        task = await self._get_or_404(task_id)
        await self.repository.delete(task)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _get_or_404(self, task_id: int) -> Task:
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundException(task_id)
        return task
