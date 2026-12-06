import asyncio
import logging
import smtplib
from email.message import EmailMessage
from urllib.parse import urlencode

from main.config import settings

logger = logging.getLogger(__name__)


def _deliver(message: EmailMessage) -> None:
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
        if settings.SMTP_STARTTLS:
            smtp.starttls()
        if settings.SMTP_USER:
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(message)


async def send_mail(to: str, subject: str, body: str) -> bool:
    """Send a plain-text email; a failure is logged, never raised to the caller."""
    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    try:
        await asyncio.to_thread(_deliver, message)
    except (smtplib.SMTPException, OSError):
        logger.warning("Mail delivery failed: %s", subject, exc_info=True)
        return False
    return True


def app_link(path: str, token: str) -> str:
    return f"{settings.APP_PUBLIC_URL}{path}?{urlencode({'token': token})}"


async def send_activation_email(to: str, name: str, token: str) -> bool:
    link = app_link("/activate", token)
    return await send_mail(
        to,
        "Ative sua conta no vet-lab",
        f"Olá, {name}.\n\nDefina sua senha para ativar a conta:\n{link}\n\n"
        f"O link expira em {settings.ACTIVATION_TOKEN_EXPIRE_HOURS} horas.",
    )


async def send_password_reset_email(to: str, token: str) -> bool:
    link = app_link("/reset-password", token)
    return await send_mail(
        to,
        "Redefinição de senha do vet-lab",
        f"Recebemos um pedido para redefinir sua senha:\n{link}\n\n"
        f"O link expira em {settings.RESET_TOKEN_EXPIRE_MINUTES} minutos. "
        "Se não foi você, ignore este email.",
    )
