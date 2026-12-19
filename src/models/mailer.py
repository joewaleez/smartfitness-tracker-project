import logging
from src.models.adapters import MailerPort

log = logging.getLogger("smart_health.mailer")


class OutboxMailer(MailerPort):
    """Recovery-message sender used for FR-05 (adapter for the 'no email service configured' deployment).

    The message is written to the server log and kept in an in-memory outbox (app.config['MAIL_OUTBOX'])
    that tests can inspect. A production deployment would add another MailerPort adapter that calls SMTP.
    """

    def __init__(self, outbox):
        self.outbox = outbox

    def send(self, to, subject, body):
        message = {"to": to, "subject": subject, "body": body}
        self.outbox.append(message)
        log.info("Password reset message queued for %s", to)
        return message
