from fastapi import APIRouter, Query, Request, status

from app.core.dependencies import TaskServiceDep
from app.core.limiter import limiter
from app.models.task import TaskStatus
from app.schemas.common import PaginatedResponse
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=PaginatedResponse[TaskResponse], summary="List tasks")
@limiter.limit("60/minute")
async def list_tasks(
    request: Request,
    service: TaskServiceDep,
    status: TaskStatus | None = Query(None, description="Filter by task status"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[TaskResponse]:
    return await service.get_tasks(status=status, page=page, size=size)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
@limiter.limit("30/minute")
async def create_task(
    request: Request,
    payload: TaskCreate,
    service: TaskServiceDep,
) -> TaskResponse:
    return await service.create_task(payload)


@router.get("/{task_id}", response_model=TaskResponse, summary="Get a task")
@limiter.limit("60/minute")
async def get_task(request: Request, task_id: int, service: TaskServiceDep) -> TaskResponse:
    return await service.get_task(task_id)


@router.patch("/{task_id}", response_model=TaskResponse, summary="Update a task")
@limiter.limit("30/minute")
async def update_task(
    request: Request,
    task_id: int,
    payload: TaskUpdate,
    service: TaskServiceDep,
) -> TaskResponse:
    return await service.update_task(task_id, payload)


@router.patch(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Mark task as completed",
)
@limiter.limit("30/minute")
async def complete_task(request: Request, task_id: int, service: TaskServiceDep) -> TaskResponse:
    return await service.complete_task(task_id)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
@limiter.limit("30/minute")
async def delete_task(request: Request, task_id: int, service: TaskServiceDep) -> None:
    await service.delete_task(task_id)
