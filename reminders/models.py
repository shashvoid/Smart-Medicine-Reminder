from django.conf import settings
from django.db import models
from django.utils import timezone


class Medicine(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="medicines")
    name = models.CharField(max_length=120)
    dosage = models.CharField(max_length=100, help_text="Example: 1 tablet (as prescribed)")
    instructions = models.TextField(blank=True)
    start_date = models.DateField(default=timezone.localdate)
    end_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    reminder_times = models.CharField(max_length=200, help_text="24-hour times separated by commas, e.g. 08:00,14:00,20:00")
    stock_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} — {self.user}"

    def times_list(self):
        result = []
        for raw in self.reminder_times.split(","):
            raw = raw.strip()
            try:
                hour, minute = raw.split(":")
                h, m = int(hour), int(minute)
                if 0 <= h <= 23 and 0 <= m <= 59:
                    result.append(f"{h:02d}:{m:02d}")
            except (ValueError, AttributeError):
                continue
        return sorted(set(result))

    def is_active_on(self, day):
        return self.start_date <= day and (self.end_date is None or day <= self.end_date)

    @property
    def stock_is_low(self):
        return self.stock_quantity <= self.low_stock_threshold


class DoseLog(models.Model):
    STATUS_CHOICES = [("taken", "Taken"), ("missed", "Missed")]
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="dose_logs")
    scheduled_date = models.DateField()
    scheduled_time = models.CharField(max_length=5)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="taken")
    recorded_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-scheduled_date", "-scheduled_time"]
        constraints = [
            models.UniqueConstraint(fields=["medicine", "scheduled_date", "scheduled_time"], name="unique_medicine_dose_slot")
        ]

    def __str__(self):
        return f"{self.medicine.name} {self.scheduled_date} {self.scheduled_time}: {self.status}"


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    whatsapp_number = models.CharField(max_length=20, blank=True, help_text="International format, e.g. +919876543210")
    whatsapp_enabled = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=20, blank=True, help_text="Phone number in international format, e.g. +919876543210")
    sms_enabled = models.BooleanField(default=False)

    def __str__(self):
        return f"Profile for {self.user}"


class ReminderDelivery(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="reminder_deliveries")
    scheduled_date = models.DateField()
    scheduled_time = models.CharField(max_length=5)
    sent_at = models.DateTimeField(auto_now_add=True)
    provider_message_id = models.CharField(max_length=100, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["medicine", "scheduled_date", "scheduled_time"], name="unique_whatsapp_reminder_delivery")]


class SMSReminderDelivery(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="sms_reminder_deliveries")
    scheduled_date = models.DateField()
    scheduled_time = models.CharField(max_length=5)
    sent_at = models.DateTimeField(auto_now_add=True)
    provider_message_id = models.CharField(max_length=100, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["medicine", "scheduled_date", "scheduled_time"], name="unique_sms_reminder_delivery")]

    def __str__(self):
        return f"SMS for {self.medicine.name} {self.scheduled_date} {self.scheduled_time}"
