"""Email service – SMTP delivery with Jinja2 HTML templates."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Jinja2 template environment
# ---------------------------------------------------------------------------

_TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "email"

_jinja_env = Environment(
    loader=FileSystemLoader(str(_TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def _render_template(template_name: str, context: dict) -> str:
    """Render a Jinja2 email template and return the HTML string."""
    try:
        template = _jinja_env.get_template(template_name)
        return template.render(**context)
    except Exception as exc:
        logger.error("Failed to render email template %r: %s", template_name, exc)
        raise


# ---------------------------------------------------------------------------
# Core send function
# ---------------------------------------------------------------------------

def send_email(
    to: str,
    subject: str,
    html_body: str,
    text_body: Optional[str] = None,
    cc: Optional[list] = None,
    bcc: Optional[list] = None,
) -> bool:
    """Send an email via configured SMTP server.

    Args:
        to:        Recipient e-mail address.
        subject:   Email subject line.
        html_body: HTML content of the email.
        text_body: Optional plain-text fallback.
        cc:        Optional CC list.
        bcc:       Optional BCC list.

    Returns:
        ``True`` on success, ``False`` on failure (errors are logged).
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.email_from_name} <{settings.email_from}>"
        msg["To"] = to
        if cc:
            msg["Cc"] = ", ".join(cc)

        if text_body:
            msg.attach(MIMEText(text_body, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        all_recipients = [to] + (cc or []) + (bcc or [])

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            if settings.email_use_tls:
                smtp.starttls()
            if settings.smtp_user and settings.smtp_password:
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.sendmail(settings.email_from, all_recipients, msg.as_string())

        logger.info("Email sent to %r: %r", to, subject)
        return True
    except Exception as exc:
        logger.error("Failed to send email to %r: %s", to, exc)
        return False


# ---------------------------------------------------------------------------
# Template-based helpers
# ---------------------------------------------------------------------------

def send_welcome_email(
    to: str,
    first_name: str,
    building_name: str,
    login_url: str = "",
) -> bool:
    """Send a welcome / account-created email to a new user.

    Args:
        to:            Recipient address.
        first_name:    User's first name for personalisation.
        building_name: Name of their associated building.
        login_url:     URL to the login page (optional).

    Returns:
        ``True`` on success.
    """
    context = {
        "first_name": first_name,
        "building_name": building_name,
        "login_url": login_url,
        "app_name": settings.app_name,
    }
    try:
        html_body = _render_template("welcome.html", context)
    except Exception:
        html_body = (
            f"<p>Welcome to {settings.app_name}, {first_name}!</p>"
            f"<p>Your account has been created for <strong>{building_name}</strong>.</p>"
        )
    return send_email(to=to, subject=f"Welcome to {settings.app_name}!", html_body=html_body)


def send_password_reset(to: str, first_name: str, reset_link: str) -> bool:
    """Send a password-reset link to the user.

    Args:
        to:         Recipient address.
        first_name: User's first name.
        reset_link: Tokenised URL to reset their password.

    Returns:
        ``True`` on success.
    """
    context = {
        "first_name": first_name,
        "reset_link": reset_link,
        "app_name": settings.app_name,
        "expire_minutes": settings.access_token_expire_minutes,
    }
    try:
        html_body = _render_template("password_reset.html", context)
    except Exception:
        html_body = (
            f"<p>Hi {first_name},</p>"
            f"<p>Click <a href='{reset_link}'>here</a> to reset your password.</p>"
        )
    return send_email(to=to, subject="Password Reset Request", html_body=html_body)


def send_maintenance_reminder(
    to: str,
    first_name: str,
    flat_number: str,
    amount: float,
    due_date: str,
    receipt_url: str = "",
) -> bool:
    """Send a maintenance dues reminder email.

    Args:
        to:          Resident's email.
        first_name:  Resident's first name.
        flat_number: Their flat number.
        amount:      Amount due (float, in INR).
        due_date:    Formatted due date string.
        receipt_url: Optional URL to pay / view receipt.

    Returns:
        ``True`` on success.
    """
    context = {
        "first_name": first_name,
        "flat_number": flat_number,
        "amount": amount,
        "due_date": due_date,
        "receipt_url": receipt_url,
        "app_name": settings.app_name,
    }
    try:
        html_body = _render_template("maintenance_reminder.html", context)
    except Exception:
        html_body = (
            f"<p>Dear {first_name},</p>"
            f"<p>Your maintenance of <strong>₹{amount:.2f}</strong> for flat "
            f"<strong>{flat_number}</strong> is due on <strong>{due_date}</strong>.</p>"
        )
    return send_email(
        to=to,
        subject=f"Maintenance Due Reminder – Flat {flat_number}",
        html_body=html_body,
    )


def send_notice_email(
    to: str,
    first_name: str,
    notice_title: str,
    notice_content: str,
    building_name: str,
) -> bool:
    """Notify a resident about a new published notice.

    Args:
        to:             Recipient address.
        first_name:     Resident's first name.
        notice_title:   Title of the notice.
        notice_content: Body text of the notice.
        building_name:  Name of the building.

    Returns:
        ``True`` on success.
    """
    context = {
        "first_name": first_name,
        "notice_title": notice_title,
        "notice_content": notice_content,
        "building_name": building_name,
        "app_name": settings.app_name,
    }
    try:
        html_body = _render_template("notice.html", context)
    except Exception:
        html_body = (
            f"<p>Dear {first_name},</p>"
            f"<p>A new notice has been published by <strong>{building_name}</strong>:</p>"
            f"<h3>{notice_title}</h3>"
            f"<p>{notice_content}</p>"
        )
    return send_email(
        to=to,
        subject=f"[{building_name}] {notice_title}",
        html_body=html_body,
    )
