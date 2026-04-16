from datetime import date, timedelta, time
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db.models import Avg

from myapp.models import Booking, Complaint, Feedback, Maid, Payment, Profile


class Command(BaseCommand):
    help = "Create sample data for the Maid Hiring Management System."

    def handle(self, *args, **options):
        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@maidcare.local",
                "is_staff": True,
                "is_superuser": True,
                "first_name": "System",
                "last_name": "Admin",
            },
        )
        if created:
            admin_user.set_password("Admin@12345")
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created admin user: admin / Admin@12345"))
        Profile.objects.update_or_create(
            user=admin_user,
            defaults={"role": Profile.ROLE_ADMIN, "phone": "9000000000", "address": "Admin Office"},
        )

        customers = [
            {
                "username": "customer_demo1",
                "first_name": "Asha",
                "last_name": "Patil",
                "email": "asha@example.com",
                "phone": "9876500001",
                "address": "Dharwad",
            },
            {
                "username": "customer_demo2",
                "first_name": "Rahul",
                "last_name": "Joshi",
                "email": "rahul@example.com",
                "phone": "9876500002",
                "address": "Hubballi",
            },
        ]

        customer_users = []
        for item in customers:
            user, created = User.objects.get_or_create(
                username=item["username"],
                defaults={
                    "first_name": item["first_name"],
                    "last_name": item["last_name"],
                    "email": item["email"],
                },
            )
            if created:
                user.set_password("Demo@12345")
                user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={"role": Profile.ROLE_USER, "phone": item["phone"], "address": item["address"]},
            )
            customer_users.append(user)

        maids = [
            {
                "username": "maid_demo1",
                "first_name": "Sita",
                "last_name": "Naik",
                "email": "sita@example.com",
                "phone": "9876500011",
                "address": "Belagavi",
                "maid": {
                    "name": "Sita Naik",
                    "age": 29,
                    "gender": "Female",
                    "skills": "Cleaning, cooking, utensil washing",
                    "experience": 5,
                    "id_proof": "Aadhaar ending 1122",
                    "contact": "9876500011",
                    "salary": Decimal("250.00"),
                    "availability": True,
                    "verified": True,
                },
            },
            {
                "username": "maid_demo2",
                "first_name": "Kavya",
                "last_name": "Sharma",
                "email": "kavya@example.com",
                "phone": "9876500012",
                "address": "Mysuru",
                "maid": {
                    "name": "Kavya Sharma",
                    "age": 33,
                    "gender": "Female",
                    "skills": "Babysitting, elder care, housekeeping",
                    "experience": 7,
                    "id_proof": "PAN ending 4455",
                    "contact": "9876500012",
                    "salary": Decimal("320.00"),
                    "availability": True,
                    "verified": True,
                },
            },
        ]

        maid_records = []
        for item in maids:
            user, created = User.objects.get_or_create(
                username=item["username"],
                defaults={
                    "first_name": item["first_name"],
                    "last_name": item["last_name"],
                    "email": item["email"],
                },
            )
            if created:
                user.set_password("Demo@12345")
                user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={"role": Profile.ROLE_MAID, "phone": item["phone"], "address": item["address"]},
            )
            maid, _ = Maid.objects.update_or_create(user=user, defaults=item["maid"])
            maid_records.append(maid)

        bookings = [
            {
                "user": customer_users[0],
                "maid": maid_records[0],
                "booking_date": date.today() + timedelta(days=1),
                "booking_time": time(9, 30),
                "duration_hours": 3,
                "status": Booking.STATUS_ACCEPTED,
            },
            {
                "user": customer_users[1],
                "maid": maid_records[1],
                "booking_date": date.today() - timedelta(days=2),
                "booking_time": time(14, 0),
                "duration_hours": 4,
                "status": Booking.STATUS_COMPLETED,
            },
        ]

        booking_records = []
        for item in bookings:
            booking, _ = Booking.objects.get_or_create(
                user=item["user"],
                maid=item["maid"],
                booking_date=item["booking_date"],
                defaults={
                    "booking_time": item["booking_time"],
                    "duration_hours": item["duration_hours"],
                    "status": item["status"],
                },
            )
            if booking.booking_time != item["booking_time"] or booking.duration_hours != item["duration_hours"] or booking.status != item["status"]:
                booking.booking_time = item["booking_time"]
                booking.duration_hours = item["duration_hours"]
                booking.status = item["status"]
                booking.save(update_fields=["booking_time", "duration_hours", "status"])
            booking_records.append(booking)

        payment_booking = booking_records[1]
        Payment.objects.update_or_create(
            booking=payment_booking,
            defaults={
                "amount": payment_booking.total_amount,
                "payment_status": Payment.STATUS_PAID,
                "transaction_id": f"TXN-{payment_booking.pk:04d}",
            },
        )

        Feedback.objects.update_or_create(
            booking=payment_booking,
            user=payment_booking.user,
            defaults={
                "maid": payment_booking.maid,
                "rating": 5,
                "comment": "Very professional and punctual service.",
            },
        )

        Complaint.objects.update_or_create(
            user=customer_users[0],
            maid=maid_records[0],
            message="Requested timing confirmation in advance.",
            defaults={"status": Complaint.STATUS_REVIEWED},
        )

        for maid in maid_records:
            avg_rating = maid.feedback_items.aggregate(avg=Avg("rating"))["avg"]
            maid.average_rating = avg_rating or Decimal("0.00")
            maid.save(update_fields=["average_rating"])

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))
        self.stdout.write("Admin login: admin / Admin@12345")
        self.stdout.write("Demo user password: Demo@12345")
