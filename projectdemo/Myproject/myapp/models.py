from decimal import Decimal

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Profile(models.Model):
    ROLE_USER = "user"
    ROLE_MAID = "maid"
    ROLE_ADMIN = "admin"

    ROLE_CHOICES = (
        (ROLE_USER, "Customer"),
        (ROLE_MAID, "Maid"),
        (ROLE_ADMIN, "Admin"),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_USER)
    phone = models.CharField(max_length=15, blank=True, default="")
    address = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["user__username"]

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Maid(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="maid_profile",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10)
    skills = models.TextField(help_text="Cooking, cleaning, babysitting, elder care, etc.")
    experience = models.PositiveIntegerField(help_text="Experience in years")
    id_proof = models.CharField(max_length=120, blank=True, default="")
    contact = models.CharField(max_length=15)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    availability = models.BooleanField(default=True)
    verified = models.BooleanField(default=False)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["-verified", "-average_rating", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("maid_detail", args=[self.pk])


class Booking(models.Model):
    STATUS_PENDING = "pending"
    STATUS_ACCEPTED = "accepted"
    STATUS_REJECTED = "rejected"
    STATUS_COMPLETED = "completed"

    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_COMPLETED, "Completed"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    maid = models.ForeignKey(Maid, on_delete=models.CASCADE, related_name="bookings", null=True, blank=True)
    booking_date = models.DateField()
    booking_time = models.TimeField(null=True, blank=True)
    duration_hours = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        maid_name = self.maid.name if self.maid else "Unassigned"
        return f"Booking #{self.pk} - {self.user.username} / {maid_name}"

    @property
    def total_amount(self):
        return (self.maid.salary * self.duration_hours) if self.maid else Decimal("0.00")


class Payment(models.Model):
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_FAILED = "failed"

    PAYMENT_STATUS = (
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_FAILED, "Failed"),
    )

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="payment")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default=STATUS_PENDING)
    payment_date = models.DateTimeField(auto_now_add=True)
    transaction_id = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["-payment_date"]

    def __str__(self):
        return f"Payment #{self.pk} - {self.booking}"


class Feedback(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="feedback_items")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="feedback_items")
    maid = models.ForeignKey(Maid, on_delete=models.CASCADE, related_name="feedback_items")
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["booking", "user"], name="unique_feedback_per_booking_user"),
        ]

    def __str__(self):
        return f"{self.maid.name} rated {self.rating}/5"


class Complaint(models.Model):
    STATUS_PENDING = "pending"
    STATUS_REVIEWED = "reviewed"
    STATUS_RESOLVED = "resolved"

    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_REVIEWED, "Reviewed"),
        (STATUS_RESOLVED, "Resolved"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="complaints")
    maid = models.ForeignKey(Maid, on_delete=models.CASCADE, related_name="complaints")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Complaint #{self.pk} - {self.user.username}"
