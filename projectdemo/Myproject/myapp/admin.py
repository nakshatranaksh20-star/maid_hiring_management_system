from django.contrib import admin

from .models import Booking, Complaint, Feedback, Maid, Payment, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email", "phone")


@admin.register(Maid)
class MaidAdmin(admin.ModelAdmin):
    list_display = ("name", "experience", "salary", "availability", "verified", "average_rating")
    list_filter = ("availability", "verified", "gender")
    search_fields = ("name", "skills", "contact")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "maid", "booking_date", "duration_hours", "status")
    list_filter = ("status", "booking_date")
    search_fields = ("user__username", "maid__name")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("booking", "amount", "payment_status", "payment_date", "transaction_id")
    list_filter = ("payment_status",)
    search_fields = ("transaction_id", "booking__user__username", "booking__maid__name")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("maid", "user", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("maid__name", "user__username", "comment")


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("user", "maid", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username", "maid__name", "message")
