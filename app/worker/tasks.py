import asyncio
import logging

from app.db.session import AsyncSessionLocal
from app.repositories.task_repository import TaskRepository
from app.services.email_service import EmailService
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Task 1: notify assignees about missed deadlines, then delete overdue tasks
# ---------------------------------------------------------------------------


@celery_app.task(
    name="app.worker.tasks.process_expired_tasks",
    bind=True,
    max_retries=3,
)
def process_expired_tasks(self) -> dict[str, int]:  # type: ignore[type-arg]
    """
    Periodic task:
    1. Send deadline-missed emails to assignees (once per task).
    2. Delete overdue non-completed tasks.
    """
    try:
        result = asyncio.run(_process_expired_async())
        logger.info(
            "Expired tasks: notified=%d, deleted=%d",
            result["notified"],
            result["deleted"],
        )
        return result
    except Exception as exc:
        logger.exception("Failed to process expired tasks: %s", exc)
        raise self.retry(exc=exc, countdown=60)


async def _process_expired_async() -> dict[str, int]:
    async with AsyncSessionLocal() as session:
        try:
            repo = TaskRepository(session)

            # Step 1: notify overdue tasks that haven't been notified yet
            overdue = await repo.get_overdue_unnotified()
            notified = 0
            for task in overdue:
                due_str = task.due_date.strftime("%Y-%m-%d %H:%M UTC") if task.due_date else "—"
                await EmailService.send_deadline_missed(
                    to=task.assignee_email,  # type: ignore[arg-type]
                    task_id=task.id,
                    task_title=task.title,
                    due_date=due_str,
                )
                task.deadline_notified = True
                notified += 1

            await session.flush()

            # Step 2: delete all overdue non-completed tasks
            deleted = await repo.delete_expired()
            await session.commit()
            return {"notified": notified, "deleted": deleted}
        except Exception:
            await session.rollback()
            raise
