from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Booking, Maid, Profile


class AuthAndDashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="customer", password="pass12345")
        Profile.objects.update_or_create(user=self.user, defaults={"role": Profile.ROLE_USER})

    def test_login_redirects_to_dashboard(self):
        response = self.client.post(reverse("login"), {"username": "customer", "password": "pass12345"})
        self.assertRedirects(response, reverse("dashboard"))

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_customer_dashboard_template_used(self):
        self.client.login(username="customer", password="pass12345")
        response = self.client.get(reverse("dashboard"))
        self.assertTemplateUsed(response, "dashboards/customer.html")


class BookingFlowTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="customer2", password="pass12345")
        Profile.objects.update_or_create(user=self.customer, defaults={"role": Profile.ROLE_USER})
        self.admin_user = User.objects.create_user(username="admin2", password="pass12345")
        Profile.objects.update_or_create(user=self.admin_user, defaults={"role": Profile.ROLE_ADMIN})
        self.maid_user = User.objects.create_user(username="maid1", password="pass12345")
        Profile.objects.update_or_create(user=self.maid_user, defaults={"role": Profile.ROLE_MAID})
        self.maid = Maid.objects.create(
            user=self.maid_user,
            name="Sita",
            age=28,
            gender="Female",
            skills="Cleaning, cooking",
            experience=4,
            contact="9999999999",
            salary=500,
            availability=True,
            verified=True,
        )

    def test_customer_can_create_booking(self):
        self.client.login(username="customer2", password="pass12345")
        response = self.client.post(
            reverse("booking_create"),
            {"booking_date": date.today(), "duration_hours": 3},
        )
        self.assertRedirects(response, reverse("booking_list"))
        self.assertEqual(Booking.objects.count(), 1)
        self.assertIsNone(Booking.objects.first().maid)

    def test_maid_specific_booking_route_shows_selected_maid_context(self):
        self.client.login(username="customer2", password="pass12345")
        response = self.client.get(reverse("maid_book", args=[self.maid.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_maid"], self.maid)

    def test_admin_can_allot_maid_to_booking(self):
        booking = Booking.objects.create(user=self.customer, booking_date=date.today(), duration_hours=2)
        self.client.login(username="admin2", password="pass12345")
        response = self.client.post(
            reverse("booking_assign", args=[booking.pk]),
            {"maid": self.maid.pk, "status": Booking.STATUS_ACCEPTED},
        )
        self.assertRedirects(response, reverse("admin_panel"))
        booking.refresh_from_db()
        self.assertEqual(booking.maid, self.maid)
