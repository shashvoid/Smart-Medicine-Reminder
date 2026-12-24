from django.contrib import admin
from django.urls import path, include
from reminders import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", views.home, name="home"),
    path("accounts/register/", views.register, name="register"),
    path("", include("reminders.urls")),
]
