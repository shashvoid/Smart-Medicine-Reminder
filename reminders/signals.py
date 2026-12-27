import json
import logging
from functools import partial
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib.auth.signals import user_logged_in
from django.db import transaction
from django.dispatch import receiver
from django.utils import timezone


logger = logging.getLogger(__name__)


def send_auth_alert(event, username, occurred_at):
    payload = {
        "from": settings.AUTH_ALERT_EMAIL_FROM,
        "to": [settings.AUTH_ALERT_EMAIL_TO],
        "subject": f"MediTrack account activity: {event}",
        "text": f"Event: {event}\nUsername: {username}\nTime: {occurred_at}\n",
    }
    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "MediTrack/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=3):
            pass
    except HTTPError as error:
        logger.warning("Resend rejected a MediTrack account alert (HTTP %s).", error.code)
        error.close()
    except (OSError, ValueError):
        logger.warning("MediTrack could not reach Resend to send an account alert.")


@receiver(user_logged_in, dispatch_uid="meditrack_account_activity_email")
def notify_owner_on_login(sender, request, user, **kwargs):
    if not (settings.RESEND_API_KEY and settings.AUTH_ALERT_EMAIL_TO and settings.AUTH_ALERT_EMAIL_FROM):
        return

    event = "New registration" if getattr(request, "meditrack_registration", False) else "Successful login"
    occurred_at = timezone.localtime().strftime("%Y-%m-%d %H:%M:%S %Z")
    transaction.on_commit(partial(send_auth_alert, event, user.get_username(), occurred_at))
