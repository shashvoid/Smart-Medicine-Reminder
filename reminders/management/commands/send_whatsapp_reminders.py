import base64
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from reminders.models import Medicine, UserProfile, ReminderDelivery

class Command(BaseCommand):
    help = "Send WhatsApp medicine reminders for the current minute using Twilio."

    def handle(self, *args, **options):
        sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
        token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
        sender = os.getenv("TWILIO_WHATSAPP_FROM", "").strip()
        if not (sid and token and sender):
            self.stderr.write(self.style.ERROR("Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_WHATSAPP_FROM first."))
            return
        now = timezone.localtime()
        today = timezone.localdate()
        current_time = now.strftime("%H:%M")
        meds = Medicine.objects.select_related("user").filter(start_date__lte=today)
        meds = [m for m in meds if m.end_date is None or m.end_date >= today]
        sent = 0
        for med in meds:
            if current_time not in med.times_list():
                continue
            profile, _ = UserProfile.objects.get_or_create(user=med.user)
            if not profile.whatsapp_enabled or not profile.whatsapp_number:
                continue
            if ReminderDelivery.objects.filter(medicine=med, scheduled_date=today, scheduled_time=current_time).exists():
                continue
            body = f"MediTrack reminder: {med.name} is scheduled now ({current_time}). Your saved instruction: {med.dosage}. Follow your clinician's instructions. Open MediTrack to record this dose."
            data = urlencode({"From": sender if sender.startswith("whatsapp:") else f"whatsapp:{sender}",
                              "To": f"whatsapp:{profile.whatsapp_number}", "Body": body}).encode()
            auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
            req = Request(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json", data=data,
                          headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"}, method="POST")
            try:
                with urlopen(req, timeout=15) as response:
                    result = json.loads(response.read().decode("utf-8"))
                ReminderDelivery.objects.create(medicine=med, scheduled_date=today, scheduled_time=current_time,
                                                provider_message_id=result.get("sid", ""))
                sent += 1
            except (HTTPError, URLError, TimeoutError, ValueError) as exc:
                self.stderr.write(f"Could not send reminder for medicine id {med.id}: {exc}")
        self.stdout.write(self.style.SUCCESS(f"WhatsApp reminders sent: {sent}"))
