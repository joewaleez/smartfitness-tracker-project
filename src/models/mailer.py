import logging

log = logging.getLogger("smart_health.mailer")


class OutboxMailer:
    """Recovery-message sender used for FR-05.

    No external email service is configured for this course deployment, so the message is written to the
    server log and kept in an in-memory outbox (app.config['MAIL_OUTBOX']) that tests can inspect.
    A production deployment would replace send() with an SMTP or email-API call.
    """

    def __init__(self, outbox):
        self.outbox = outbox

    def send(self, to, subject, body):
        message = {"to": to, "subject": subject, "body": body}
        self.outbox.append(message)
        log.info("Password reset message queued for %s", to)
        return message
