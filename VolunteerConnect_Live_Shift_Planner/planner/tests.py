from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Event, Shift, Signup

class ShiftSignupTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="volunteer", password="StrongPass123!")
        self.event = Event.objects.create(title="Community Day", location="Chennai", start_date=timezone.localdate(),
            end_date=timezone.localdate(), created_by=self.user)
        self.shift = Shift.objects.create(event=self.event, title="Welcome desk", start_at=timezone.now()+timedelta(days=1),
            end_at=timezone.now()+timedelta(days=1, hours=2), capacity=1)
    def test_signup_confirms_place(self):
        self.client.login(username="volunteer", password="StrongPass123!")
        response = self.client.post(reverse("signup_shift", args=[self.shift.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Signup.objects.filter(shift=self.shift, volunteer=self.user, status="CONFIRMED").exists())
