import logging
from typing import Any, Dict

from agents import function_tool
from sendgrid.helpers.mail import Content, Email, Mail, To

from deep_research.client.sendgrid import SendGridClient

logger = logging.getLogger(__name__)


class Tools:
    def __init__(self, sendgrid_client: SendGridClient):
        self.sendgrid_client = sendgrid_client

    @property
    def build(self) -> Dict[str, Any]:
        @function_tool
        def send_email(subject: str, html_body: str) -> Dict[str, str]:
            """Send an email with the given subject and HTML body"""
            from_email = Email(self.sendgrid_client.from_email)
            to_email = To(self.sendgrid_client.to_email)  # Change to your recipient
            content = Content("text/html", html_body)
            mail = Mail(from_email, to_email, subject, content).get()
            self.sendgrid_client.sg.client.mail.send.post(request_body=mail)
            return {"status": "success"}

        return {
            "send_email": send_email,
        }
