
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import userprofile


class EmailSignupForm(forms.Form):
    email = forms.EmailField(label="Email address")
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput,
    )
    confirm_password = forms.CharField(
        label="Confirm password",
        strip=False,
        widget=forms.PasswordInput,
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        user_model = get_user_model()
        if user_model.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists. Please log in."
            )
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        email = cleaned_data.get("email")

        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")

        if password:
            user_model = get_user_model()
            candidate = user_model(email=email)
            try:
                validate_password(password, user=candidate)
            except ValidationError as error:
                self.add_error("password", error)

        return cleaned_data


class EmailOTPRequestForm(forms.Form):
    email = forms.EmailField(label="Email address")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class EmailOTPVerifyForm(forms.Form):
    code = forms.RegexField(
        regex=r"^\d{6}$",
        label="Verification code",
        error_messages={"invalid": "Enter the 6-digit code from your email."},
    )


class UserProfileForm(forms.ModelForm):
    password = forms.CharField(
        label="Password for email login (optional)",
        required=False,
        strip=False,
        widget=forms.PasswordInput,
    )
    confirm_password = forms.CharField(
        label="Confirm password",
        required=False,
        strip=False,
        widget=forms.PasswordInput,
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user or getattr(self.instance, "user", None)

    class Meta:
        model = userprofile

        fields = [
            "age",
            "gender",
            "height",
            "weight",
            "activity_level",
            "fitness_goal",
        ]

        widgets = {
            "age": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your age"
            }),
            "gender": forms.Select(attrs={
                "class": "form-control"
            }),
            "height": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Height in cm"
            }),
            "weight": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Weight in kg"
            }),
            "activity_level": forms.Select(attrs={
                "class": "form-control"
            }),
            "fitness_goal": forms.Select(attrs={
                "class": "form-control"
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if confirm_password and not password:
            self.add_error("password", "Enter a password to confirm it.")

        if password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")

        if password:
            try:
                validate_password(password, user=self.user)
            except ValidationError as error:
                self.add_error("password", error)

        return cleaned_data


from django import forms
from .models import userprofile


class UpdateProfileForm(forms.ModelForm):

    class Meta:
        model = userprofile

        fields = [
            'age',
            'gender',
            'height',
            'weight',
            'activity_level',
            'fitness_goal'
        ]

        widgets = {
            'age': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'gender': forms.Select(attrs={
                'class': 'form-control'
            }),

            'height': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'weight': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'activity_level': forms.Select(attrs={
                'class': 'form-control'
            }),

            'fitness_goal': forms.Select(attrs={
                'class': 'form-control'
            }),
        }