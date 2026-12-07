import json
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Q
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import SignUpForm, EventForm, ShiftForm, AnnouncementForm
from .models import Event, Shift, Signup, Announcement, AuditLog, Attendance

def role_of(user):
    return getattr(getattr(user, "profile", None), "role", "VOLUNTEER")

def can_manage(user):
    return user.is_superuser or role_of(user) in ("ORGANIZER", "ADMIN")

def log_action(user, action, obj, detail=""):
    AuditLog.objects.create(actor=user, action=action, object_type=obj.__class__.__name__,
                            object_id=obj.pk, detail=detail[:255])

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        user.email = form.cleaned_data["email"]
        user.first_name = form.cleaned_data["first_name"]
        user.save()
        login(request, user)
        messages.success(request, "Your volunteer account is ready.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    now = timezone.now()
    shifts = Shift.objects.select_related("event", "zone").annotate(
        filled=Count("signups", filter=Q(signups__status="CONFIRMED"))
    ).filter(end_at__gte=now)
    my_signups = Signup.objects.filter(volunteer=request.user, status="CONFIRMED").select_related("shift", "shift__event")
    context = {
        "shifts": shifts[:8], "my_signups": my_signups[:5],
        "events_count": Event.objects.count(), "volunteers_count": User.objects.filter(is_active=True).count(),
        "open_shifts": shifts.filter(filled__lt=models_capacity_expr()).count(),
        "announcements": Announcement.objects.filter(active=True)[:3],
        "role": role_of(request.user), "can_manage": can_manage(request.user),
    }
    return render(request, "planner/dashboard.html", context)

def models_capacity_expr():
    from django.db.models import F
    return F("capacity")

@login_required
def shift_list(request):
    qs = Shift.objects.select_related("event", "zone").annotate(
        filled=Count("signups", filter=Q(signups__status="CONFIRMED"))
    ).filter(end_at__gte=timezone.now())
    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(event__title__icontains=query) | Q(zone__name__icontains=query))
    return render(request, "planner/shifts.html", {"shifts": qs, "query": query, "my_ids": set(
        Signup.objects.filter(volunteer=request.user, status="CONFIRMED").values_list("shift_id", flat=True))})

@login_required
@require_POST
def signup_shift(request, shift_id):
    with transaction.atomic():
        shift = get_object_or_404(Shift.objects.select_for_update(), pk=shift_id)
        if shift.end_at <= timezone.now():
            messages.error(request, "This shift has already ended.")
            return redirect("shifts")
        existing = Signup.objects.filter(shift=shift, volunteer=request.user).first()
        if existing and existing.status == "CONFIRMED":
            messages.info(request, "You are already registered for this shift.")
            return redirect("shifts")
        # Prevent the same volunteer being booked into overlapping shifts.
        overlaps = Signup.objects.filter(volunteer=request.user, status="CONFIRMED",
            shift__start_at__lt=shift.end_at, shift__end_at__gt=shift.start_at).exclude(shift=shift)
        if overlaps.exists():
            messages.error(request, "This shift overlaps with another confirmed booking.")
            return redirect("shifts")
        if shift.signups.filter(status="CONFIRMED").count() >= shift.capacity:
            messages.error(request, "This shift is full. Please choose another vacancy.")
            return redirect("shifts")
        if existing:
            existing.status = "CONFIRMED"
            existing.save(update_fields=["status"])
            signup = existing
        else:
            signup = Signup.objects.create(shift=shift, volunteer=request.user)
        log_action(request.user, "Volunteer registered", signup, shift.title)
    messages.success(request, "Your place is confirmed.")
    return redirect("shifts")

@login_required
@require_POST
def withdraw_shift(request, signup_id):
    signup = get_object_or_404(Signup, pk=signup_id, volunteer=request.user)
    signup.status = "WITHDRAWN"
    signup.save(update_fields=["status"])
    log_action(request.user, "Volunteer withdrew", signup, signup.shift.title)
    messages.success(request, "You have withdrawn from the shift.")
    return redirect("my_schedule")

@login_required
def my_schedule(request):
    signups = Signup.objects.filter(volunteer=request.user, status="CONFIRMED").select_related("shift", "shift__event", "shift__zone")
    return render(request, "planner/my_schedule.html", {"signups": signups})

@login_required
def create_event(request):
    if not can_manage(request.user): return HttpResponseForbidden("You do not have permission to create events.")
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False); event.created_by = request.user; event.save()
        log_action(request.user, "Event created", event, event.title)
        messages.success(request, "Event created. You can now add shifts.")
        return redirect("create_shift")
    return render(request, "planner/form_page.html", {"form": form, "heading": "Create an event", "subheading": "Set up the community activity details."})

@login_required
def create_shift(request):
    if not can_manage(request.user): return HttpResponseForbidden("You do not have permission to create shifts.")
    form = ShiftForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        shift = form.save()
        log_action(request.user, "Shift published", shift, shift.title)
        messages.success(request, "Shift published to the live planner.")
        return redirect("shifts")
    return render(request, "planner/form_page.html", {"form": form, "heading": "Publish a shift", "subheading": "Add a time slot and volunteer capacity."})

@login_required
def announcements(request):
    items = Announcement.objects.filter(active=True)
    return render(request, "planner/announcements.html", {"announcements": items, "can_manage": can_manage(request.user)})

@login_required
def create_announcement(request):
    if not can_manage(request.user): return HttpResponseForbidden("You do not have permission to publish announcements.")
    form = AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False); item.created_by = request.user; item.save()
        log_action(request.user, "Announcement published", item, item.title)
        messages.success(request, "Announcement published.")
        return redirect("announcements")
    return render(request, "planner/form_page.html", {"form": form, "heading": "New announcement", "subheading": "Share an update with all volunteers."})

@login_required
def attendance(request):
    if not can_manage(request.user) and role_of(request.user) != "ZONE_LEAD":
        return HttpResponseForbidden("Attendance is available to coordinators and zone leads.")
    signups = Signup.objects.filter(status="CONFIRMED").select_related("volunteer", "shift", "shift__event")
    return render(request, "planner/attendance.html", {"signups": signups[:100]})

@login_required
@require_POST
def mark_attendance(request, signup_id):
    if not can_manage(request.user) and role_of(request.user) != "ZONE_LEAD":
        return HttpResponseForbidden("Not permitted.")
    signup = get_object_or_404(Signup, pk=signup_id, status="CONFIRMED")
    Attendance.objects.update_or_create(signup=signup, defaults={"present": request.POST.get("present") == "yes", "marked_by": request.user})
    log_action(request.user, "Attendance updated", signup, f"present={request.POST.get('present')}")
    messages.success(request, "Attendance updated.")
    return redirect("attendance")

@login_required
def live_status(request):
    """Small polling endpoint used by the dashboard to refresh shift counts."""
    data = list(Shift.objects.filter(end_at__gte=timezone.now()).annotate(
        filled=Count("signups", filter=Q(signups__status="CONFIRMED"))
    ).values("id", "capacity", "filled", "updated_at")[:100])
    for item in data:
        item["vacancies"] = max(item["capacity"] - item["filled"], 0)
        item["updated_at"] = item["updated_at"].isoformat()
    return JsonResponse({"updated_at": timezone.now().isoformat(), "shifts": data})

@login_required
def audit_log(request):
    if not can_manage(request.user): return HttpResponseForbidden("Not permitted.")
    return render(request, "planner/audit.html", {"logs": AuditLog.objects.select_related("actor")[:100]})
