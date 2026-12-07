from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Event, Shift, Announcement

class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["title", "description", "location", "start_date", "end_date"]
        widgets = {"start_date": forms.DateInput(attrs={"type":"date"}), "end_date": forms.DateInput(attrs={"type":"date"})}

class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = ["event", "zone", "title", "start_at", "end_at", "capacity", "notes"]
        widgets = {"start_at": forms.DateTimeInput(attrs={"type":"datetime-local"}), "end_at": forms.DateTimeInput(attrs={"type":"datetime-local"})}

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "message", "active"]
