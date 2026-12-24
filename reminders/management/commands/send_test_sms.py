import os
from django.core.management.base import BaseCommand, CommandError
from twilio.rest import Client

class Command(BaseCommand):
    help = "Send one test SMS to a phone number you own or have consent to contact."

    def add_arguments(self, parser):
        parser.add_argument("--to", required=True, help="Destination in E.164 format, e.g. +919876543210")

    def handle(self, *args, **options):
        sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
        token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
        sender = os.getenv("TWILIO_SMS_FROM", "").strip()
        to = options["to"].strip()
        if not (sid and token and sender):
            raise CommandError("Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_SMS_FROM first.")
        if not (to.startswith("+") and to[1:].isdigit()):
            raise CommandError("Use international format, for example +919876543210.")
        try:
            message = Client(sid, token).messages.create(
                body="MediTrack test SMS: your SMS configuration is working.",
                from_=sender, to=to)
        except Exception as exc:
            raise CommandError(f"Twilio could not submit the test SMS: {exc}")
        self.stdout.write(self.style.SUCCESS(f"Test SMS submitted. Message SID: {message.sid}; status: {message.status}"))
