from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("shifts/", views.shift_list, name="shifts"),
    path("shifts/<int:shift_id>/signup/", views.signup_shift, name="signup_shift"),
    path("schedule/", views.my_schedule, name="my_schedule"),
    path("schedule/<int:signup_id>/withdraw/", views.withdraw_shift, name="withdraw_shift"),
    path("events/new/", views.create_event, name="create_event"),
    path("shifts/new/", views.create_shift, name="create_shift"),
    path("announcements/", views.announcements, name="announcements"),
    path("announcements/new/", views.create_announcement, name="create_announcement"),
    path("attendance/", views.attendance, name="attendance"),
    path("attendance/<int:signup_id>/", views.mark_attendance, name="mark_attendance"),
    path("audit/", views.audit_log, name="audit_log"),
    path("api/live-status/", views.live_status, name="live_status"),
]
