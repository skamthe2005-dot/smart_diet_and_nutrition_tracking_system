from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from .models import userprofile
from django.utils.text import slugify
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.password_validation import validate_password
import secrets
from nutrition.models import MealEntry, AIFoodEntry
from django.contrib.auth import login, authenticate
from django.core.mail import send_mail
from django.core.cache import cache
from datetime import timedelta
from django.utils import timezone
from accounts.calculations import daily_requirement
from django.contrib.auth.decorators import login_required
from nutrition.models import MealEntry
from django.conf import settings
from django.core import signing
from django.urls import reverse
from django.contrib.auth import logout
from django.core.exceptions import ValidationError
from django.contrib import messages
from smtplib import SMTPException
import hashlib
import time
from .forms import (
    EmailOTPRequestForm,
    EmailOTPVerifyForm,
    EmailSignupForm,
    UserProfileForm,
)
from .models import userprofile


import secrets

from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import timedelta

from .models import EmailOTP


User = get_user_model()
OTP_TTL_SECONDS = 10 * 60
OTP_RESEND_SECONDS = 60
OTP_MAX_ATTEMPTS = 5


def _username_for_email(email):
    username_max_length = User._meta.get_field("username").max_length
    username_base = (slugify(email.partition("@")[0]) or "user")[
        :username_max_length
    ]
    username = username_base
    suffix = 1
    while User.objects.filter(username=username).exists():
        suffix_text = str(suffix)
        username = (
            f"{username_base[:username_max_length - len(suffix_text)]}"
            f"{suffix_text}"
        )
        suffix += 1
    return username


def _clear_email_otp(session):
    for key in (
        "email_otp_email",
        "email_otp_hash",
        "email_otp_expires_at",
        "email_otp_attempts",
    ):
        session.pop(key, None)

def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect('login')

    return redirect('dashboard')

@login_required
def after_login(request):

    profile = userprofile.objects.filter(
        user=request.user
    ).first()

    if profile is None:
        return redirect("complete_profile")

    required_fields = [
        profile.age,
        profile.gender,
        profile.height,
        profile.weight,
        profile.activity_level,
        profile.fitness_goal,
    ]

    if any(value is None or value == "" for value in required_fields):
        return redirect("complete_profile")

    return redirect("dashboard")




@login_required
def complete_profile(request):

    # Get existing profile or None
    profile = userprofile.objects.filter(
        user=request.user
    ).first()

    # Check whether profile is already completed
    if profile and all([
        profile.age,
        profile.gender,
        profile.height,
        profile.weight,
        profile.activity_level,
        profile.fitness_goal,
    ]):
        return redirect("dashboard")

    # Handle profile form submission
    if request.method == "POST":

        form = UserProfileForm(
            request.POST,
            instance=profile,
            user=request.user,
        )

        if form.is_valid():

            # Save profile information
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()

            # Save login password
            password = form.cleaned_data["password"]

            request.user.set_password(password)
            request.user.save()

            # Keep user logged in after password update
            from django.contrib.auth import update_session_auth_hash

            update_session_auth_hash(
                request,
                request.user
            )

            messages.success(
                request,
                "Your profile has been completed successfully!"
            )

            return redirect("dashboard")

    else:

        form = UserProfileForm(
            instance=profile,
            user=request.user,
        )

    return render(
        request,
        "complete_profile.html",
        {
            "form": form
        }
    )


def about(request):
    return render(request,"about.html")


from django.utils import timezone
from .models import userprofile
from nutrition.models import MealEntry


@login_required
def dashboard(request):

    # 1. Get logged-in user's profile
    profile = userprofile.objects.filter(user=request.user).first()

    if profile is None:
        return redirect("complete_profile")

    # 2. Calculate daily requirements
    requirements = daily_requirement(profile)

    bmr = float(requirements["bmr"])
    tdee = float(requirements["tdee"])
    calorie_target = float(requirements["calories_target"])
    protein_target = float(requirements["protein_target"])

    # 3. Get today's date
    today = timezone.localdate()

    # 4. Get manual meal entries
    meal_entries = MealEntry.objects.filter(
        user=request.user,
        date=today
    ).select_related("food")

    # 5. Get AI meal entries
    ai_entries = AIFoodEntry.objects.filter(
        user=request.user,
        date=today
    )

    # 6. Initialize nutrition totals
    total_calories = 0
    total_protein = 0
    total_carbs = 0
    total_fats = 0
    total_fiber = 0

    # 7. Calculate manual meal nutrition
    for entry in meal_entries:

        food = entry.food
        quantity = float(entry.quantity)

        if entry.unit == "grams":

            multiplier = quantity / 100

            total_calories += float(
                food.calories_per_100g or 0
            ) * multiplier

            total_protein += float(
                food.protein_per_100g or 0
            ) * multiplier

            total_carbs += float(
                food.carbs_per_100g or 0
            ) * multiplier

            total_fats += float(
                food.fats_per_100g or 0
            ) * multiplier

            total_fiber += float(
                food.fiber_per_100g or 0
            ) * multiplier

        elif entry.unit == "piece":

            total_calories += float(
                food.calories_per_piece or 0
            ) * quantity

            total_protein += float(
                food.protein_per_piece or 0
            ) * quantity

            total_carbs += float(
                food.carbs_per_piece or 0
            ) * quantity

            total_fats += float(
                food.fats_per_piece or 0
            ) * quantity

            total_fiber += float(
                food.fiber_per_piece or 0
            ) * quantity

    # 8. Calculate AI meal nutrition
    for entry in ai_entries:

        total_calories += float(entry.calories)
        total_protein += float(entry.protein)
        total_carbs += float(entry.carbs)
        total_fats += float(entry.fats)
        total_fiber += float(entry.fiber)

    # 9. Round nutrition totals
    total_calories = round(total_calories, 2)
    total_protein = round(total_protein, 2)
    total_carbs = round(total_carbs, 2)
    total_fats = round(total_fats, 2)
    total_fiber = round(total_fiber, 2)

    # 10. Calculate remaining nutrition
    remaining_calories = round(
        max(0, calorie_target - total_calories), 2
    )

    remaining_protein = round(
        max(0, protein_target - total_protein), 2
    )

    # 11. Calculate progress percentages
    calorie_progress = min(
        100,
        round(
            (total_calories / calorie_target) * 100, 2
        )
    ) if calorie_target > 0 else 0

    protein_progress = min(
        100,
        round(
            (total_protein / protein_target) * 100, 2
        )
    ) if protein_target > 0 else 0

    # 12. Dashboard context
    context = {

        "profile": profile,

        "bmr": bmr,
        "tdee": tdee,

        "calorie_target": calorie_target,
        "protein_target": protein_target,

        "total_calories": total_calories,
        "total_protein": total_protein,
        "total_carbs": total_carbs,
        "total_fats": total_fats,
        "total_fiber": total_fiber,

        "remaining_calories": remaining_calories,
        "remaining_protein": remaining_protein,

        "calorie_progress": calorie_progress,
        "protein_progress": protein_progress,

        "meal_entries": meal_entries,
        "ai_entries": ai_entries,
    }

    return render(
        request,
        "dashboard.html",
        context
    )


def update_profile(request):
    return render(request,"update_profile.html")


def home(request):
    return render(request,"home.html")


def email_otp(request):
    form = EmailOTPRequestForm(
        request.POST if request.method == "POST" else None
    )
    error = None

    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        cache_key = "email-otp-send:" + hashlib.sha256(
            email.encode("utf-8")
        ).hexdigest()

        if not cache.add(cache_key, True, timeout=OTP_RESEND_SECONDS):
            error = "Please wait a minute before requesting another code."
        else:
            code = f"{secrets.randbelow(1_000_000):06d}"
            try:
                send_mail(
                    "Your NutriTrack verification code",
                    (
                        f"Your NutriTrack verification code is {code}. "
                        "It expires in 10 minutes."
                    ),
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
            except (OSError, SMTPException):
                cache.delete(cache_key)
                error = (
                    "We couldn't send your verification code. "
                    "Please try again later."
                )
            else:
                request.session["email_otp_email"] = email
                request.session["email_otp_hash"] = make_password(code)
                request.session["email_otp_expires_at"] = (
                    time.time() + OTP_TTL_SECONDS
                )
                request.session["email_otp_attempts"] = 0
                return redirect("verify_email_otp")

    return render(request, "email_otp.html", {
        "form": form,
        "error": error,
    })


def verify_email_otp(request):
    email = request.session.get("email_otp_email")
    if not email:
        return redirect("email_otp")

    form = EmailOTPVerifyForm(
        request.POST if request.method == "POST" else None
    )
    error = None

    if request.method == "POST" and form.is_valid():
        expires_at = request.session.get("email_otp_expires_at", 0)
        if time.time() >= expires_at:
            _clear_email_otp(request.session)
            error = "This code has expired. Request a new one."
        elif request.session.get("email_otp_attempts", 0) >= OTP_MAX_ATTEMPTS:
            _clear_email_otp(request.session)
            error = "Too many incorrect attempts. Request a new code."
        elif check_password(
            form.cleaned_data["code"],
            request.session.get("email_otp_hash", ""),
        ):
            _clear_email_otp(request.session)
            matching_users = User.objects.filter(email__iexact=email)
            if matching_users.count() > 1:
                error = (
                    "We couldn't sign you in with this email. "
                    "Please contact support."
                )
            else:
                user = matching_users.first()
                if user is None:
                    user = User.objects.create_user(
                        username=_username_for_email(email),
                        email=email,
                    )
                auth_login(
                    request,
                    user,
                    backend="django.contrib.auth.backends.ModelBackend",
                )
                # return redirect("after_login")
                return redirect("complete_profile")
        else:
            attempts = request.session.get("email_otp_attempts", 0) + 1
            request.session["email_otp_attempts"] = attempts
            if attempts >= OTP_MAX_ATTEMPTS:
                _clear_email_otp(request.session)
                error = "Too many incorrect attempts. Request a new code."
            else:
                error = "That code is incorrect. Please try again."

    return render(request, "email_otp.html", {
        "email": email,
        "form": form,
        "error": error,
    })


def signin(request):
    form = EmailSignupForm(
        request.POST if request.method == "POST" else None
    )
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        user = User.objects.create_user(
            username=_username_for_email(email),
            email=email,
            password=form.cleaned_data["password"],
        )
        auth_login(
            request,
            user,
            backend="django.contrib.auth.backends.ModelBackend",
        )
        return redirect("after_login")

    return render(request, "signin.html", {"form": form})



def login_view(request):
    if request.method == "POST":
        email = (request.POST.get("email") or "").strip()
        password = request.POST.get("password") or ""
        matching_users = User.objects.filter(email__iexact=email)

        if matching_users.count() == 1:
            account = matching_users.first()
            user = authenticate(
                request,
                username=account.username,
                password=password,
            )
            if user is not None:
                auth_login(request, user)
                return redirect("after_login")

        return render(request, "login.html", {
            "error": "Invalid email or password.",
            "email": email,
        })

    return render(request, "login.html")


def send_otp(request):

    if request.method == "POST":

        email = request.POST.get("email", "").strip().lower()

        # Validate email
        if not email:
            messages.error(request, "Please enter your email.")
            return redirect("signup")

        # Check whether email already exists
        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("signup")

        # Check resend cooldown
        existing_otp = EmailOTP.objects.filter(
            email=email,
            purpose=EmailOTP.PURPOSE_SIGNUP,
        ).first()

        if existing_otp:
            elapsed = timezone.now() - existing_otp.created_at

            if elapsed < timedelta(seconds=60):
                messages.error(
                    request,
                    "Please wait 60 seconds before requesting another OTP."
                )
                return redirect("signup")

        # Generate 6 digit OTP
        otp = str(secrets.randbelow(900000) + 100000)

        # Hash OTP
        otp_hash = make_password(otp)

        # Save OTP in database
        EmailOTP.objects.update_or_create(
            email=email,
            purpose=EmailOTP.PURPOSE_SIGNUP,
            defaults={
                "otp_hash": otp_hash,
                "created_at": timezone.now(),
                "attempts": 0
            }
        )

        # Send OTP through Gmail
        try:

            send_mail(
                subject="NutriTrack - Email Verification OTP",

                message=f"""
Hello!

Your NutriTrack verification OTP is: {otp}

This OTP is valid for 5 minutes.

Please do not share this OTP with anyone.

Regards,
NutriTrack Team
                """,

                from_email=None,

                recipient_list=[email],

                fail_silently=False
            )

            request.session["verify_email"] = email

            messages.success(
                request,
                "OTP sent successfully. Check your email."
            )

            return redirect("verify_otp")

        except Exception as e:

            EmailOTP.objects.filter(email=email).delete()

            messages.error(
                request,
                "Unable to send OTP. Please try again."
            )

            print("Email error:", e)

            return redirect("signup")

    return redirect("signup")


def verify_otp(request):
    email = request.session.get("verify_email")

    if not email:
        if request.user.is_authenticated:
            return redirect("after_login")
        messages.error(request, "Please request OTP first.")
        return redirect("signup")

    if request.method == "POST":
        entered_otp = request.POST.get("otp", "").strip()

        try:
            otp_obj = EmailOTP.objects.get(
                email=email,
                purpose=EmailOTP.PURPOSE_SIGNUP,
            )
        except EmailOTP.DoesNotExist:
            if User.objects.filter(email__iexact=email).exists():
                return redirect("complete_profile")
            messages.error(request, "Please request a new OTP.")
            return redirect("signup")

        if otp_obj.is_expired():
            otp_obj.delete()
            request.session.pop("verify_email", None)
            messages.error(request, "OTP expired. Please request a new OTP.")
            return redirect("signup")

        if otp_obj.attempts >= 5:
            otp_obj.delete()
            request.session.pop("verify_email", None)
            messages.error(request, "Too many incorrect attempts.")
            return redirect("signup")

        if check_password(entered_otp, otp_obj.otp_hash):
            from django.db import transaction

            with transaction.atomic():
                # Check if email is already registered
                if User.objects.filter(email__iexact=email).exists():
                    otp_obj.delete()
                    request.session.pop("verify_email", None)
                    messages.error(request, "This email is already registered. Please login.")
                    return redirect("login")

                deleted_count, _ = EmailOTP.objects.filter(pk=otp_obj.pk).delete()
                if deleted_count == 0:
                    return redirect("complete_profile")

                # Create user with an unusable password initially
                user = User.objects.create_user(
                    username=_username_for_email(email),
                    email=email,
                )

            request.session.pop("verify_email", None)

            # Log in the newly verified user
            auth_login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend",
            )

            messages.success(
                request,
                "Email verified successfully! Complete your profile."
            )

            return redirect("complete_profile")

        else:
            otp_obj.attempts += 1
            otp_obj.save(update_fields=["attempts"])
            remaining = 5 - otp_obj.attempts
            if remaining <= 0:
                otp_obj.delete()
                request.session.pop("verify_email", None)
                messages.error(request, "Too many incorrect attempts. Please request a new OTP.")
                return redirect("signup")
            messages.error(request, f"Invalid OTP. {remaining} attempts remaining.")

    return render(request, "verify_otp.html", {"email": email})

def complete_signup(request):

    email = request.session.get("email_verified")

    if not email:
        messages.error(request, "Please verify your email first.")
        return redirect("signup")

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not username or not password:
            messages.error(request, "All fields are required.")
            return redirect("complete_signup")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("complete_signup")

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Account already exists.")
            return redirect("login")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("complete_signup")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        request.session.pop("email_verified", None)

        login(request, user)

        messages.success(request, "Account created successfully!")

        return redirect("dashboard")

    return render(request, "complete_signup.html")


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import userprofile
from .forms import UpdateProfileForm


@login_required
def my_profile(request):

    profile = get_object_or_404(
        userprofile,
        user=request.user
    )

    return render(request, 'profile.html', {
        'profile': profile
    })


@login_required
def update_profile(request):

    profile = get_object_or_404(
        userprofile,
        user=request.user
    )

    if request.method == 'POST':

        form = UpdateProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Profile updated successfully!"
            )

            return redirect('my_profile')

    else:
        form = UpdateProfileForm(instance=profile)

    return render(request, 'update_profile.html', {
        'form': form
    })


def forgot_password(request):

    if request.method == "POST":

        email = request.POST.get("email", "").strip().lower()

        if not email:
            messages.error(request, "Please enter your email.")
            return redirect("forgot_password")

        user = User.objects.filter(email__iexact=email).first()

        if not user:
            messages.info(
                request,
                "If an account exists with this email, reset instructions will be sent."
            )
            return redirect("forgot_password")

        # Generate OTP
        otp = str(secrets.randbelow(900000) + 100000)

        # Save hashed OTP
        otp_obj, created = EmailOTP.objects.get_or_create(
            email=email
        )

        otp_obj.otp_hash = make_password(otp)
        otp_obj.created_at = timezone.now()
        otp_obj.attempts = 0
        otp_obj.save()

        # Send OTP
        try:

            result = send_mail(
                subject="NutriTrack - Password Reset OTP",
                message=(
                    f"Hello,\n\n"
                    f"Your password reset OTP is: {otp}\n\n"
                    f"This OTP is valid for 5 minutes.\n\n"
                    f"NutriTrack Team"
                ),
                from_email=None,
                recipient_list=[email],
                fail_silently=False
            )

            if result != 1:
                raise Exception("Email was not sent.")

        except Exception as e:

            print("EMAIL ERROR:", repr(e))

            messages.error(
                request,
                "Unable to send OTP. Please check email configuration."
            )

            return redirect("forgot_password")

        # Store session
        request.session["reset_email"] = email
        request.session.pop("reset_verified", None)

        messages.success(
            request,
            "OTP sent successfully. Check your email."
        )

        return redirect("verify_reset_otp")

    return render(request, "forgot_password.html")


def verify_reset_otp(request):

    email = request.session.get("reset_email")

    if not email:
        return redirect("forgot_password")

    try:
        otp_obj = EmailOTP.objects.get(email=email)

    except EmailOTP.DoesNotExist:
        messages.error(request, "Please request a new OTP.")
        return redirect("forgot_password")

    if otp_obj.is_expired():
        otp_obj.delete()
        messages.error(request, "OTP expired. Please request a new one.")
        return redirect("forgot_password")

    if otp_obj.attempts >= 5:
        otp_obj.delete()
        messages.error(
            request,
            "Maximum attempts exceeded. Request a new OTP."
        )
        return redirect("forgot_password")

    if request.method == "POST":

        entered_otp = request.POST.get("otp", "").strip()

        otp_obj.attempts += 1
        otp_obj.save(update_fields=["attempts"])

        if check_password(entered_otp, otp_obj.otp_hash):

            otp_obj.delete()

            request.session["reset_verified"] = True

            return redirect("reset_password")

        messages.error(request, "Invalid OTP. Please try again.")

    return render(request, "verify_reset_otp.html")


def reset_password(request):

    email = request.session.get("reset_email")

    if not email or not request.session.get("reset_verified"):
        return redirect("forgot_password")

    try:
        user = User.objects.get(email__iexact=email)

    except User.DoesNotExist:
        request.session.pop("reset_email", None)
        request.session.pop("reset_verified", None)
        return redirect("forgot_password")

    if request.method == "POST":

        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("reset_password")

        try:
            validate_password(password, user=user)

        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)

            return redirect("reset_password")

        # Update password securely
        user.set_password(password)
        user.save()

        # Clear reset session
        request.session.pop("reset_email", None)
        request.session.pop("reset_verified", None)

        messages.success(
            request,
            "Password changed successfully. Please login."
        )

        return redirect("login")

    return render(request, "reset_password.html")
