from datetime import datetime, timezone

from sqlalchemy import delete, select

from app.models.task import Task, TaskStatus
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    model = Task

    async def get_paginated(
        self,
        status: TaskStatus | None,
        page: int,
        size: int,
    ) -> tuple[list[Task], int]:
        filters = []
        if status is not None:
            filters.append(Task.status == status)

        offset = (page - 1) * size
        return await self.get_all(*filters, offset=offset, limit=size)

    async def get_overdue_unnotified(self) -> list[Task]:
        """Return non-completed overdue tasks that haven't been notified yet."""
        now = datetime.now(tz=timezone.utc)
        stmt = (
            select(Task)
            .where(Task.due_date < now)
            .where(Task.status != TaskStatus.completed)
            .where(Task.deadline_notified.is_(False))
            .where(Task.assignee_email.isnot(None))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete_expired(self) -> int:
        """Delete all non-completed tasks whose due_date is in the past.

        Returns the number of deleted rows.
        """
        now = datetime.now(tz=timezone.utc)
        stmt = (
            delete(Task)
            .where(Task.due_date < now)
            .where(Task.status != TaskStatus.completed)
            .execution_options(synchronize_session="fetch")
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount
