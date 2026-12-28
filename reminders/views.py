from datetime import date, datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import MedicineForm, RegisterForm, UserProfileForm
from .models import Medicine, DoseLog, UserProfile


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "home.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            request.meditrack_registration = True
            login(request, user)
            messages.success(request, "Your account was created.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


def get_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


@login_required
def profile_settings(request):
    profile = get_profile(request.user)
    if request.method == "POST":
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Reminder settings saved.")
            return redirect("profile_settings")
    else:
        form = UserProfileForm(instance=profile)
    return render(request, "reminders/settings.html", {"form": form})


@login_required
def dashboard(request):
    now = timezone.localtime()
    today = now.date()
    now_time = now.strftime("%H:%M")
    medicines = Medicine.objects.filter(user=request.user)
    active = [m for m in medicines if m.is_active_on(today)]
    schedule = []
    for med in active:
        for time_str in med.times_list():
            log = DoseLog.objects.filter(medicine=med, scheduled_date=today, scheduled_time=time_str).first()
            schedule.append({
                "medicine": med, "time": time_str, "log": log,
                "is_due": time_str <= now_time,
                "sort_key": time_str,
            })
    schedule.sort(key=lambda item: item["sort_key"])
    expiring_soon = medicines.filter(expiry_date__isnull=False, expiry_date__gte=today,
                                      expiry_date__lte=today + timedelta(days=30)).order_by("expiry_date")
    expired = medicines.filter(expiry_date__lt=today).order_by("expiry_date")
    low_stock = [m for m in medicines if m.stock_is_low]
    taken_today = DoseLog.objects.filter(medicine__user=request.user, scheduled_date=today, status="taken").count()
    context = {
        "today": today, "schedule": schedule, "medicine_count": medicines.count(),
        "active_count": len(active), "taken_today": taken_today,
        "expiring_soon": expiring_soon, "expired": expired, "low_stock": low_stock,
        "notification_items": [
            {
                "id": row["medicine"].pk,
                "name": row["medicine"].name,
                "time": row["time"],
                "dosage": row["medicine"].dosage,
                "dueAt": int(datetime.combine(today, time.fromisoformat(row["time"]), now.tzinfo).timestamp() * 1000),
            }
            for row in schedule if row["log"] is None
        ],
    }
    return render(request, "reminders/dashboard.html", context)


@login_required
def medicine_list(request):
    medicines = Medicine.objects.filter(user=request.user)
    return render(request, "reminders/medicine_list.html", {"medicines": medicines, "today": timezone.localdate()})


@login_required
def medicine_create(request):
    if request.method == "POST":
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save(commit=False)
            medicine.user = request.user
            medicine.save()
            messages.success(request, f"{medicine.name} was added.")
            return redirect("medicine_list")
    else:
        form = MedicineForm()
    return render(request, "reminders/medicine_form.html", {"form": form, "page_title": "Add medicine"})


@login_required
def medicine_edit(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == "POST":
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicine details updated.")
            return redirect("medicine_list")
    else:
        form = MedicineForm(instance=medicine)
    return render(request, "reminders/medicine_form.html", {"form": form, "page_title": "Edit medicine"})


@login_required
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == "POST":
        name = medicine.name
        medicine.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("medicine_list")
    return render(request, "reminders/medicine_confirm_delete.html", {"medicine": medicine})


@login_required
def record_dose(request, medicine_id, dose_date, dose_time, status):
    if request.method != "POST" or status not in ("taken", "missed"):
        return redirect("dashboard")
    medicine = get_object_or_404(Medicine, pk=medicine_id, user=request.user)
    try:
        day = date.fromisoformat(dose_date)
        datetime.strptime(dose_time, "%H:%M")
    except ValueError:
        messages.error(request, "Invalid dose date or time.")
        return redirect("dashboard")
    if not medicine.is_active_on(day) or dose_time not in medicine.times_list():
        messages.error(request, "That dose is not part of this medicine's schedule.")
        return redirect("dashboard")
    with transaction.atomic():
        log = DoseLog.objects.select_for_update().filter(medicine=medicine, scheduled_date=day, scheduled_time=dose_time).first()
        if log and log.status == "taken":
            messages.info(request, "This dose is already marked taken; stock was not changed again.")
            return redirect("dashboard")
        if status == "taken" and medicine.stock_quantity > 0:
            medicine.stock_quantity -= 1
            medicine.save(update_fields=["stock_quantity"])
        elif status == "taken" and medicine.stock_quantity == 0:
            messages.error(request, "Stock is zero. Update stock before recording a dose as taken. No dose was recorded.")
            return redirect("dashboard")
        if log:
            log.status = status
            log.save(update_fields=["status", "recorded_at"])
        else:
            DoseLog.objects.create(medicine=medicine, scheduled_date=day, scheduled_time=dose_time, status=status)
    messages.success(request, f"{medicine.name}: marked {status}." + (" Stock reduced by 1." if status == "taken" else ""))
    return redirect("dashboard")


@login_required
def history(request):
    logs = DoseLog.objects.filter(medicine__user=request.user).select_related("medicine")
    return render(request, "reminders/history.html", {"logs": logs[:200]})
