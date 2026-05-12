from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


async def get_task_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AsyncGenerator[TaskService, None]:
    repository = TaskRepository(session)
    yield TaskService(repository)


TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
