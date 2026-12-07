from django.contrib import admin
from .models import Profile, Event, Zone, Shift, Signup, Attendance, Announcement, AuditLog

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "zone")
    list_filter = ("role",)
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "start_date", "end_date")
@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ("title", "event", "start_at", "end_at", "capacity")
    list_filter = ("event", "zone")
@admin.register(Signup)
class SignupAdmin(admin.ModelAdmin):
    list_display = ("volunteer", "shift", "status", "created_at")
    list_filter = ("status",)
admin.site.register(Zone)
admin.site.register(Attendance)
admin.site.register(Announcement)
admin.site.register(AuditLog)
