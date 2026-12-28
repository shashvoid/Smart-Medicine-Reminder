from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path(
        "reminder-worker.js",
        TemplateView.as_view(template_name="reminders/notification_worker.js", content_type="application/javascript"),
        name="reminder_worker",
    ),
    path("medicines/", views.medicine_list, name="medicine_list"),
    path("medicines/add/", views.medicine_create, name="medicine_create"),
    path("medicines/<int:pk>/edit/", views.medicine_edit, name="medicine_edit"),
    path("medicines/<int:pk>/delete/", views.medicine_delete, name="medicine_delete"),
    path("dose/<int:medicine_id>/<str:dose_date>/<str:dose_time>/<str:status>/", views.record_dose, name="record_dose"),
    path("history/", views.history, name="history"),
    path("settings/", views.profile_settings, name="profile_settings"),
]
