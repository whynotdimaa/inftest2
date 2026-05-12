import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Async SMTP email sender. Silently skips sending when email_enabled=False."""

    @staticmethod
    async def send(to: str, subject: str, body_html: str) -> None:
        if not settings.email_enabled:
            logger.info("[Email disabled] Would send '%s' to %s", subject, to)
            return
        if not settings.smtp_from:
            logger.warning("SMTP_FROM not configured, skipping email.")
            return

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.smtp_from
        msg["To"] = to
        msg.attach(MIMEText(body_html, "html", "utf-8"))

        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_username,
                password=settings.smtp_password,
                start_tls=settings.smtp_tls,
            )
            logger.info("Email '%s' sent to %s", subject, to)
        except Exception as exc:
            logger.exception("Failed to send email to %s: %s", to, exc)

    # ------------------------------------------------------------------
    # Pre-built templates
    # ------------------------------------------------------------------

    @classmethod
    async def send_task_completed(cls, to: str, task_id: int, task_title: str) -> None:
        subject = f"✅ Task completed: {task_title}"
        body = f"""
        <h2>Task completed</h2>
        <p>Your task <strong>#{task_id} — {task_title}</strong> has been marked as <strong>completed</strong>.</p>
        <p>Well done! 🎉</p>
        """
        await cls.send(to, subject, body)

    @classmethod
    async def send_deadline_missed(cls, to: str, task_id: int, task_title: str, due_date: str) -> None:
        subject = f"⚠️ Deadline missed: {task_title}"
        body = f"""
        <h2>Deadline missed</h2>
        <p>The task <strong>#{task_id} — {task_title}</strong> was due on <strong>{due_date}</strong>
        and has not been completed yet.</p>
        <p>Please review and update its status.</p>
        """
        await cls.send(to, subject, body)
