import os
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from twilio.rest import Client
from reminders.models import Medicine, UserProfile, SMSReminderDelivery


class Command(BaseCommand):
    help = "Send SMS medicine reminders scheduled for the current minute."

    def handle(self, *args, **options):
        sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
        token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
        sender = os.getenv("TWILIO_SMS_FROM", "").strip()
        if not (sid and token and sender):
            self.stderr.write(self.style.ERROR(
                "Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_SMS_FROM first."))
            return

        now = timezone.localtime()
        today = timezone.localdate()
        current_time = now.strftime("%H:%M")
        client = Client(sid, token)
        meds = Medicine.objects.select_related("user").filter(start_date__lte=today)
        meds = [m for m in meds if m.end_date is None or m.end_date >= today]
        sent = 0
        for med in meds:
            if current_time not in med.times_list():
                continue
            profile, _ = UserProfile.objects.get_or_create(user=med.user)
            if not profile.sms_enabled or not profile.phone_number:
                continue
            if SMSReminderDelivery.objects.filter(medicine=med, scheduled_date=today, scheduled_time=current_time).exists():
                continue
            body = (f"MediTrack reminder: {med.name} is scheduled now ({current_time}). "
                    f"Saved instruction: {med.dosage}. Follow your clinician's instructions. "
                    "Open MediTrack to record this dose.")
            try:
                message = client.messages.create(body=body, from_=sender, to=profile.phone_number)
                SMSReminderDelivery.objects.create(
                    medicine=med, scheduled_date=today, scheduled_time=current_time,
                    provider_message_id=message.sid or "")
                sent += 1
                self.stdout.write(f"Submitted SMS for medicine id {med.id}; SID={message.sid}")
            except Exception as exc:
                self.stderr.write(self.style.ERROR(f"SMS failed for medicine id {med.id}: {exc}"))
        self.stdout.write(self.style.SUCCESS(f"SMS reminders submitted: {sent}"))
