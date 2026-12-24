from django.contrib import admin
from .models import Medicine, DoseLog, UserProfile, ReminderDelivery, SMSReminderDelivery

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "start_date", "end_date", "expiry_date", "stock_quantity")
    search_fields = ("name", "user__username")

@admin.register(DoseLog)
class DoseLogAdmin(admin.ModelAdmin):
    list_display = ("medicine", "scheduled_date", "scheduled_time", "status", "recorded_at")
    list_filter = ("status", "scheduled_date")

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "whatsapp_number", "whatsapp_enabled")

@admin.register(ReminderDelivery)
class ReminderDeliveryAdmin(admin.ModelAdmin):
    list_display = ("medicine", "scheduled_date", "scheduled_time", "sent_at", "provider_message_id")


@admin.register(SMSReminderDelivery)
class SMSReminderDeliveryAdmin(admin.ModelAdmin):
    list_display = ("medicine", "scheduled_date", "scheduled_time", "sent_at", "provider_message_id")
    list_filter = ("scheduled_date",)
