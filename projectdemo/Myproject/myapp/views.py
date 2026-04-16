from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg, Q, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    BookingAssignmentForm,
    BookingForm,
    BookingStatusForm,
    ComplaintForm,
    FeedbackForm,
    MaidForm,
    PaymentForm,
    ProfileForm,
    UserRegisterForm,
)
from .models import Booking, Complaint, Feedback, Maid, Payment, Profile


def home(request):
    featured_maids = Maid.objects.filter(verified=True).order_by("-average_rating", "name")[:6]
    stats = {
        "maids": Maid.objects.count(),
        "bookings": Booking.objects.count(),
        "payments": Payment.objects.filter(payment_status=Payment.STATUS_PAID).count(),
    }
    return render(request, "home.html", {"featured_maids": featured_maids, "stats": stats})


def about(request):
    return render(request, "about.html")


def services(request):
    return render(request, "services.html")


def contact(request):
    return render(request, "contact.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = UserRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data["password"])
        user.save()
        Profile.objects.update_or_create(
            user=user,
            defaults={
                "role": form.cleaned_data["role"],
                "phone": form.cleaned_data["phone"],
                "address": form.cleaned_data["address"],
            },
        )
        if form.cleaned_data["role"] == Profile.ROLE_MAID:
            Maid.objects.get_or_create(
                user=user,
                defaults={
                    "name": f"{user.first_name} {user.last_name}".strip() or user.username,
                    "age": 18,
                    "gender": "Not specified",
                    "skills": "General housekeeping",
                    "experience": 0,
                    "id_proof": "",
                    "contact": form.cleaned_data["phone"] or "Not provided",
                    "salary": 0,
                    "availability": True,
                    "verified": False,
                },
            )
        messages.success(request, "Your account has been created. Please log in.")
        return redirect("login")
    return render(request, "register.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            Profile.objects.get_or_create(user=user, defaults={"role": Profile.ROLE_USER})
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    return render(request, "login.html")


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


def _profile_for(user):
    profile, _ = Profile.objects.get_or_create(user=user, defaults={"role": Profile.ROLE_USER})
    return profile


def _user_role(user):
    if not user.is_authenticated:
        return None
    return _profile_for(user).role


def _is_admin(user):
    return _user_role(user) == Profile.ROLE_ADMIN or user.is_superuser


def _is_maid(user):
    return _user_role(user) == Profile.ROLE_MAID


def _maid_for_user(user):
    return Maid.objects.filter(user=user).first()


def _dashboard_context(user):
    role = _user_role(user)
    bookings = Booking.objects.select_related("maid", "user")
    complaints = Complaint.objects.select_related("maid", "user")
    payments = Payment.objects.select_related("booking", "booking__maid", "booking__user")

    if _is_admin(user):
        return {
            "role": role,
            "stats": {
                "total_maids": Maid.objects.count(),
                "active_bookings": bookings.exclude(status=Booking.STATUS_COMPLETED).count(),
                "total_customers": User.objects.filter(profile__role=Profile.ROLE_USER).count(),
                "paid_revenue": payments.filter(payment_status=Payment.STATUS_PAID).aggregate(total=Sum("amount"))["total"] or 0,
            },
            "recent_bookings": bookings[:5],
            "recent_complaints": complaints[:5],
        }

    if role == Profile.ROLE_MAID:
        maid = _maid_for_user(user)
        maid_bookings = bookings.filter(maid=maid) if maid else bookings.none()
        return {
            "role": role,
            "maid_profile": maid,
            "stats": {
                "total_jobs": maid_bookings.count(),
                "pending_jobs": maid_bookings.filter(status=Booking.STATUS_PENDING).count(),
                "completed_jobs": maid_bookings.filter(status=Booking.STATUS_COMPLETED).count(),
                "average_rating": maid.average_rating if maid else 0,
            },
            "recent_bookings": maid_bookings[:5],
            "recent_complaints": complaints.filter(maid=maid)[:5] if maid else complaints.none(),
        }

    user_bookings = bookings.filter(user=user)
    return {
        "role": role,
        "stats": {
            "my_bookings": user_bookings.count(),
            "pending_payments": Payment.objects.filter(booking__user=user, payment_status=Payment.STATUS_PENDING).count(),
            "completed_services": user_bookings.filter(status=Booking.STATUS_COMPLETED).count(),
            "complaints": complaints.filter(user=user).count(),
        },
        "recent_bookings": user_bookings[:5],
        "recent_complaints": complaints.filter(user=user)[:5],
    }


@login_required
def dashboard(request):
    role = _user_role(request.user)
    context = _dashboard_context(request.user)
    if _is_admin(request.user):
        template_name = "dashboards/admin.html"
    elif role == Profile.ROLE_MAID:
        template_name = "dashboards/maid.html"
    else:
        template_name = "dashboards/customer.html"
    return render(request, template_name, context)


@login_required
def admin_panel(request):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can access the admin panel.")
    bookings = Booking.objects.select_related("user", "maid").order_by("-created_at")
    context = {
        "pending_allotments": bookings.filter(maid__isnull=True)[:8],
        "recent_assignments": bookings.filter(maid__isnull=False)[:8],
        "open_complaints": Complaint.objects.select_related("user", "maid").exclude(status=Complaint.STATUS_RESOLVED)[:8],
    }
    return render(request, "admin/panel.html", context)


@login_required
def profile_list(request):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can view all profiles.")
    profiles = Profile.objects.select_related("user").all()
    return render(request, "profiles/list.html", {"profiles": profiles})


@login_required
def profile_detail(request, pk):
    profile = get_object_or_404(Profile.objects.select_related("user"), pk=pk)
    if not _is_admin(request.user) and profile.user != request.user:
        return HttpResponseForbidden("You do not have permission to view this profile.")
    return render(request, "profiles/detail.html", {"profile": profile})


@login_required
def profile_update(request, pk=None):
    if pk and _is_admin(request.user):
        profile = get_object_or_404(Profile, pk=pk)
    else:
        profile = _profile_for(request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("profile_detail", pk=profile.pk)
    return render(request, "profiles/form.html", {"form": form, "title": "Update Profile"})


@login_required
def maid_list(request):
    maids = Maid.objects.all()
    search = request.GET.get("search", "").strip()
    availability = request.GET.get("availability", "").strip()
    if search:
        maids = maids.filter(Q(name__icontains=search) | Q(skills__icontains=search))
    if availability == "available":
        maids = maids.filter(availability=True)
    elif availability == "unavailable":
        maids = maids.filter(availability=False)
    return render(
        request,
        "maids/list.html",
        {
            "maids": maids,
            "search": search,
            "availability": availability,
            "can_book": _user_role(request.user) == Profile.ROLE_USER,
        },
    )


@login_required
def maid_detail(request, pk):
    maid = get_object_or_404(
        Maid.objects.select_related("user").prefetch_related("feedback_items__user"),
        pk=pk,
    )
    return render(
        request,
        "maids/detail.html",
        {
            "maid": maid,
            "can_book": _user_role(request.user) == Profile.ROLE_USER,
        },
    )


@login_required
def maid_create(request):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can add maid profiles.")
    form = MaidForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Maid record created successfully.")
        return redirect("maid_list")
    return render(request, "shared/form.html", {"form": form, "title": "Add Maid"})


@login_required
def maid_update(request, pk):
    maid = get_object_or_404(Maid, pk=pk)
    if not _is_admin(request.user) and maid.user != request.user:
        return HttpResponseForbidden("You do not have permission to edit this maid profile.")
    form = MaidForm(request.POST or None, instance=maid)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Maid record updated successfully.")
        return redirect("maid_detail", pk=maid.pk)
    return render(request, "shared/form.html", {"form": form, "title": "Edit Maid"})


@login_required
def maid_delete(request, pk):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can delete maid profiles.")
    maid = get_object_or_404(Maid, pk=pk)
    if request.method == "POST":
        maid.delete()
        messages.success(request, "Maid record deleted.")
        return redirect("maid_list")
    return render(request, "shared/confirm_delete.html", {"object": maid, "title": "Delete Maid"})


@login_required
def booking_list(request):
    bookings = Booking.objects.select_related("maid", "user")
    if _is_admin(request.user):
        pass
    elif _is_maid(request.user):
        maid = _maid_for_user(request.user)
        bookings = bookings.filter(maid=maid) if maid else bookings.none()
    else:
        bookings = bookings.filter(user=request.user)
    return render(
        request,
        "bookings/list.html",
        {
            "bookings": bookings,
            "role": _user_role(request.user),
        },
    )


@login_required
def booking_create(request, maid_id=None):
    if _user_role(request.user) != Profile.ROLE_USER:
        return HttpResponseForbidden("Only customers can create bookings.")

    selected_maid = None
    if maid_id:
        selected_maid = get_object_or_404(Maid.objects.filter(availability=True), pk=maid_id)
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.user = request.user
        booking.maid = None
        booking.save()
        messages.success(request, "Booking request submitted. Admin will allot a maid shortly.")
        return redirect("booking_list")
    return render(
        request,
        "bookings/create.html",
        {
            "form": form,
            "title": "Book a Maid",
            "selected_maid": selected_maid,
        },
    )


@login_required
def booking_update_status(request, pk):
    booking = get_object_or_404(Booking.objects.select_related("maid", "user"), pk=pk)
    if not _is_admin(request.user) and (not booking.maid or booking.maid.user != request.user):
        return HttpResponseForbidden("Only the assigned maid or admin can update the booking status.")
    form = BookingStatusForm(request.POST or None, instance=booking)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Booking status updated.")
        return redirect("booking_list")
    return render(request, "shared/form.html", {"form": form, "title": "Update Booking Status"})


@login_required
def booking_assign(request, pk):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can allot maids.")
    booking = get_object_or_404(Booking.objects.select_related("user", "maid"), pk=pk)
    form = BookingAssignmentForm(request.POST or None, instance=booking)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Maid allotment updated successfully.")
        return redirect("admin_panel")
    return render(
        request,
        "admin/assign_booking.html",
        {"form": form, "booking": booking, "title": "Allot Maid to Booking"},
    )


@login_required
def booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if not _is_admin(request.user) and booking.user != request.user:
        return HttpResponseForbidden("You do not have permission to cancel this booking.")
    if request.method == "POST":
        booking.delete()
        messages.success(request, "Booking deleted successfully.")
        return redirect("booking_list")
    return render(request, "shared/confirm_delete.html", {"object": booking, "title": "Delete Booking"})


@login_required
def payment_list(request):
    payments = Payment.objects.select_related("booking", "booking__maid", "booking__user")
    if not _is_admin(request.user):
        payments = payments.filter(booking__user=request.user)
    return render(request, "payments/list.html", {"payments": payments, "role": _user_role(request.user)})


@login_required
def payment_create(request, booking_id=None):
    if _is_admin(request.user):
        booking_queryset = Booking.objects.exclude(payment__isnull=False).filter(maid__isnull=False)
    else:
        booking_queryset = Booking.objects.filter(user=request.user, maid__isnull=False).exclude(payment__isnull=False)
    form = PaymentForm(request.POST or None, booking_queryset=booking_queryset)
    if booking_id:
        booking = get_object_or_404(booking_queryset, pk=booking_id)
        form.fields["booking"].initial = booking
        form.fields["amount"].initial = booking.total_amount
    if request.method == "POST" and form.is_valid():
        payment = form.save()
        messages.success(request, f"Payment recorded with transaction ID {payment.transaction_id}.")
        return redirect("payment_list")
    return render(request, "shared/form.html", {"form": form, "title": "Make Payment"})


@login_required
def payment_delete(request, pk):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can delete payments.")
    payment = get_object_or_404(Payment, pk=pk)
    if request.method == "POST":
        payment.delete()
        messages.success(request, "Payment deleted.")
        return redirect("payment_list")
    return render(request, "shared/confirm_delete.html", {"object": payment, "title": "Delete Payment"})


@login_required
def feedback_list(request):
    feedback_items = Feedback.objects.select_related("maid", "user", "booking")
    if _is_admin(request.user):
        pass
    elif _is_maid(request.user):
        maid = _maid_for_user(request.user)
        feedback_items = feedback_items.filter(maid=maid) if maid else feedback_items.none()
    else:
        feedback_items = feedback_items.filter(user=request.user)
    return render(request, "feedback/list.html", {"feedback_items": feedback_items})


@login_required
def feedback_create(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related("maid", "user"), pk=booking_id, user=request.user)
    if not booking.maid:
        messages.error(request, "Feedback cannot be submitted until a maid is allotted.")
        return redirect("booking_list")
    if booking.status != Booking.STATUS_COMPLETED:
        messages.error(request, "Feedback can only be submitted after the booking is completed.")
        return redirect("booking_list")
    feedback = Feedback.objects.filter(booking=booking, user=request.user).first()
    form = FeedbackForm(request.POST or None, instance=feedback)
    if request.method == "POST" and form.is_valid():
        record = form.save(commit=False)
        record.booking = booking
        record.user = request.user
        record.maid = booking.maid
        record.save()
        avg_rating = booking.maid.feedback_items.aggregate(avg=Avg("rating"))["avg"] or 0
        booking.maid.average_rating = round(avg_rating, 2)
        booking.maid.save(update_fields=["average_rating"])
        messages.success(request, "Feedback submitted successfully.")
        return redirect("feedback_list")
    return render(request, "shared/form.html", {"form": form, "title": "Submit Feedback"})


@login_required
def complaint_list(request):
    complaints = Complaint.objects.select_related("maid", "user")
    if _is_admin(request.user):
        pass
    elif _is_maid(request.user):
        maid = _maid_for_user(request.user)
        complaints = complaints.filter(maid=maid) if maid else complaints.none()
    else:
        complaints = complaints.filter(user=request.user)
    return render(request, "complaints/list.html", {"complaints": complaints, "role": _user_role(request.user)})


@login_required
def complaint_create(request):
    form = ComplaintForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        complaint = form.save(commit=False)
        complaint.user = request.user
        complaint.save()
        messages.success(request, "Complaint submitted successfully.")
        return redirect("complaint_list")
    return render(request, "shared/form.html", {"form": form, "title": "Raise Complaint"})


@login_required
def complaint_update_status(request, pk):
    if not _is_admin(request.user):
        return HttpResponseForbidden("Only admins can update complaint status.")
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status", Complaint.STATUS_PENDING)
        valid_statuses = {choice[0] for choice in Complaint.STATUS_CHOICES}
        if new_status in valid_statuses:
            complaint.status = new_status
            complaint.save(update_fields=["status"])
            messages.success(request, "Complaint status updated.")
        return redirect("complaint_list")
    return render(request, "complaints/status_form.html", {"complaint": complaint, "status_choices": Complaint.STATUS_CHOICES})
