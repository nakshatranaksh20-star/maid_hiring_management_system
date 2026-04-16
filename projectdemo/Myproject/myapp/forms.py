from django import forms
from django.contrib.auth.models import User

from .models import Booking, Complaint, Feedback, Maid, Payment, Profile


FORM_INPUT_CLASS = "form-control"


class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": FORM_INPUT_CLASS}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={"class": FORM_INPUT_CLASS}))
    role = forms.ChoiceField(
        choices=[(Profile.ROLE_USER, "Customer"), (Profile.ROLE_MAID, "Maid")],
        widget=forms.Select(attrs={"class": FORM_INPUT_CLASS}),
    )
    phone = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs={"class": FORM_INPUT_CLASS}))
    address = forms.CharField(required=False, widget=forms.Textarea(attrs={"class": FORM_INPUT_CLASS, "rows": 3}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email", "password"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "last_name": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "username": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "email": forms.EmailInput(attrs={"class": FORM_INPUT_CLASS}),
        }

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("password") != cleaned_data.get("confirm_password"):
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["role", "phone", "address"]
        widgets = {
            "role": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "phone": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "address": forms.Textarea(attrs={"class": FORM_INPUT_CLASS, "rows": 3}),
        }


class MaidForm(forms.ModelForm):
    class Meta:
        model = Maid
        fields = [
            "user",
            "name",
            "age",
            "gender",
            "skills",
            "experience",
            "id_proof",
            "contact",
            "salary",
            "availability",
            "verified",
        ]
        widgets = {
            "user": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "name": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "age": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS}),
            "gender": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "skills": forms.Textarea(attrs={"class": FORM_INPUT_CLASS, "rows": 3}),
            "experience": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS}),
            "id_proof": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "contact": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
            "salary": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS, "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].required = False
        linked_user_ids = list(Maid.objects.exclude(user__isnull=True).values_list("user_id", flat=True))
        if self.instance.pk and self.instance.user_id in linked_user_ids:
            linked_user_ids.remove(self.instance.user_id)
        self.fields["user"].queryset = User.objects.exclude(id__in=linked_user_ids).order_by("username")


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["booking_date", "booking_time", "duration_hours"]
        widgets = {
            "booking_date": forms.DateInput(attrs={"class": FORM_INPUT_CLASS, "type": "date"}),
            "booking_time": forms.TimeInput(attrs={"class": FORM_INPUT_CLASS, "type": "time"}),
            "duration_hours": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS, "min": 1}),
        }


class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["status"]
        widgets = {"status": forms.Select(attrs={"class": FORM_INPUT_CLASS})}


class BookingAssignmentForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["maid", "status"]
        widgets = {
            "maid": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "status": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["maid"].queryset = Maid.objects.filter(availability=True, verified=True).order_by("name")


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["booking", "amount", "payment_status", "transaction_id"]
        widgets = {
            "booking": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "amount": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS, "step": "0.01"}),
            "payment_status": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "transaction_id": forms.TextInput(attrs={"class": FORM_INPUT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        booking_queryset = kwargs.pop("booking_queryset", None)
        super().__init__(*args, **kwargs)
        if booking_queryset is not None:
            self.fields["booking"].queryset = booking_queryset


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.NumberInput(attrs={"class": FORM_INPUT_CLASS, "min": 1, "max": 5}),
            "comment": forms.Textarea(attrs={"class": FORM_INPUT_CLASS, "rows": 4}),
        }


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ["maid", "message"]
        widgets = {
            "maid": forms.Select(attrs={"class": FORM_INPUT_CLASS}),
            "message": forms.Textarea(attrs={"class": FORM_INPUT_CLASS, "rows": 4}),
        }
