import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
from app.config import settings

logger = logging.getLogger(__name__)

DIGEST_TEMPLATE = """
Hi there,

Here's your weekly LinkVault summary:

{% for link in links %}
  /{{ link.slug }} — {{ link.clicks }} clicks this week ({{ link.url }})
{% endfor %}

Login to see full analytics: {{ base_url }}/dashboard

—LinkVault
"""


class EmailService:
    def send_digest(self, to_email: str, stats: list):
        body = Template(DIGEST_TEMPLATE).render(
            links=stats,
            base_url=settings.BASE_URL,
        )

        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Your weekly LinkVault digest"
        msg["From"] = settings.SMTP_USER
        msg["To"] = to_email
        msg.attach(MIMEText(body, "plain"))

        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_USER, to_email, msg.as_string())
        except Exception as e:
            # Log but don't crash the worker
            logger.error("Failed to send digest to %s: %s", to_email, e)
