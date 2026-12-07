from django.conf import settings
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    ROLE_CHOICES = [
        ("VOLUNTEER", "Volunteer"), ("ORGANIZER", "Organizer"),
        ("ZONE_LEAD", "Zone Lead"), ("ADMIN", "Administrator"),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="VOLUNTEER")
    zone = models.CharField(max_length=100, blank=True)
    def __str__(self):
        return f"{self.user.username} — {self.get_role_display()}"

class Event(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=180)
    start_date = models.DateField()
    end_date = models.DateField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_events")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["start_date", "title"]
    def __str__(self):
        return self.title

class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)
    lead = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    def __str__(self):
        return self.name

class Shift(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="shifts")
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=140)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["start_at"]
    def __str__(self):
        return f"{self.title} — {self.event.title}"
    @property
    def confirmed_count(self):
        return self.signups.filter(status="CONFIRMED").count()
    @property
    def vacancies(self):
        return max(self.capacity - self.confirmed_count, 0)

class Signup(models.Model):
    STATUS = [("CONFIRMED", "Confirmed"), ("WITHDRAWN", "Withdrawn")]
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="signups")
    volunteer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="signups")
    status = models.CharField(max_length=12, choices=STATUS, default="CONFIRMED")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["shift", "volunteer"], name="unique_volunteer_shift")]
        ordering = ["-created_at"]
    def __str__(self):
        return f"{self.volunteer} / {self.shift}"

class Attendance(models.Model):
    signup = models.OneToOneField(Signup, on_delete=models.CASCADE, related_name="attendance")
    present = models.BooleanField(default=False)
    marked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    marked_at = models.DateTimeField(auto_now=True)

class Announcement(models.Model):
    title = models.CharField(max_length=160)
    message = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)
    class Meta:
        ordering = ["-created_at"]

class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=100)
    object_type = models.CharField(max_length=80)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        ordering = ["-created_at"]
