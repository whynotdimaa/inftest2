from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Buy groceries"])
    description: str | None = Field(None, examples=["Milk, eggs, bread"])
    assignee_email: EmailStr | None = Field(None, examples=["user@example.com"])
    due_date: datetime | None = Field(None, examples=["2025-12-31T23:59:00Z"])


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    assignee_email: EmailStr | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    assignee_email: str | None
    status: TaskStatus
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
