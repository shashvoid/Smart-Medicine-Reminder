from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Medicine


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = [
            "name", "dosage", "instructions", "start_date", "end_date",
            "expiry_date", "reminder_times", "stock_quantity", "low_stock_threshold"
        ]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
            "instructions": forms.Textarea(attrs={"rows": 3}),
            "reminder_times": forms.TextInput(attrs={"placeholder": "08:00,14:00,20:00"}),
        }

    def clean_reminder_times(self):
        value = self.cleaned_data["reminder_times"]
        times = [part.strip() for part in value.split(",") if part.strip()]
        if not times:
            raise forms.ValidationError("Enter at least one reminder time, e.g. 08:00.")
        for item in times:
            try:
                h, m = item.split(":")
                if not (0 <= int(h) <= 23 and 0 <= int(m) <= 59):
                    raise ValueError
            except (ValueError, TypeError):
                raise forms.ValidationError(f"'{item}' is not a valid 24-hour time. Use HH:MM, e.g. 08:30.")
        return ",".join(sorted(set(f"{int(t.split(':')[0]):02d}:{int(t.split(':')[1]):02d}" for t in times)))

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", "End date cannot be before start date.")
        return cleaned


from .models import UserProfile

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["whatsapp_number", "whatsapp_enabled", "phone_number", "sms_enabled"]
        widgets = {
            "whatsapp_number": forms.TextInput(attrs={"placeholder": "+919876543210", "autocomplete": "tel"}),
            "phone_number": forms.TextInput(attrs={"placeholder": "+919876543210", "autocomplete": "tel"}),
        }

    def clean_phone_number(self):
        number = self.cleaned_data.get("phone_number", "").strip().replace(" ", "").replace("-", "")
        if number and (not number.startswith("+") or not number[1:].isdigit() or len(number) < 9 or len(number) > 16):
            raise forms.ValidationError("Use international format, e.g. +919876543210.")
        return number

    def clean_whatsapp_number(self):
        number = self.cleaned_data.get("whatsapp_number", "").strip().replace(" ", "")
        if number and (not number.startswith("+") or not number[1:].isdigit() or len(number) < 9 or len(number) > 16):
            raise forms.ValidationError("Use international format, e.g. +919876543210.")
        return number
