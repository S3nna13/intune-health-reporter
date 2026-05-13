"""Optional SendGrid email delivery."""

import logging
from pathlib import Path

from reporter.config import settings

logger = logging.getLogger(__name__)


def send_report(recipient: str, subject: str, html_path: str) -> None:
    """Send the HTML report via SendGrid if configured."""
    if not settings.SENDGRID_API_KEY or not settings.SENDER_EMAIL:
        logger.info("SendGrid not configured, skipping email delivery")
        return

    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Attachment, FileContent, FileName, FileType, Mail

        html_content = Path(html_path).read_text()
        message = Mail(
            from_email=settings.SENDER_EMAIL,
            to_emails=recipient,
            subject=subject,
            html_content=html_content,
        )
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = sg.send(message)
        logger.info("Email sent to %s (status %s)", recipient, response.status_code)
    except Exception as e:
        logger.error("Failed to send email: %s", e)
