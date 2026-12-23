import re
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse
from django.test import override_settings

from accounts.calculations import daily_requirement


User = get_user_model()


class EmailPasswordAuthenticationTests(TestCase):
    def test_email_signup_creates_and_logs_in_user(self):
        response = self.client.post(reverse("signin"), {
            "email": "new.person@example.com",
            "password": "Valid!Passphrase_9284",
            "confirm_password": "Valid!Passphrase_9284",
        })

        user = User.objects.get(email="new.person@example.com")
        self.assertRedirects(
            response,
            reverse("after_login"),
            fetch_redirect_response=False,
        )
        self.assertEqual(
            str(self.client.session["_auth_user_id"]),
            str(user.pk),
        )

    def test_signup_rejects_existing_email_without_creating_user(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="Valid!Passphrase_9284",
        )

        response = self.client.post(reverse("signin"), {
            "email": "EXISTING@example.com",
            "password": "Valid!Passphrase_9284",
            "confirm_password": "Valid!Passphrase_9284",
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            User.objects.filter(email__iexact="existing@example.com").count(),
            1,
        )

    def test_login_accepts_email_case_insensitively(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="Valid!Passphrase_9284",
        )

        response = self.client.post(reverse("login"), {
            "email": "EXISTING@example.com",
            "password": "Valid!Passphrase_9284",
        })

        self.assertRedirects(
            response,
            reverse("after_login"),
            fetch_redirect_response=False,
        )

    def test_login_rejects_invalid_password(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="Valid!Passphrase_9284",
        )

        response = self.client.post(reverse("login"), {
            "email": "existing@example.com",
            "password": "Wrong!Passphrase_9284",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid email or password.")


class ActivityLevelCompatibilityTests(TestCase):
    def test_current_and_previously_saved_activity_values_are_supported(self):
        activity_levels = [
            "sedentary",
            "lightly_active",
            "moderately_active",
            "very_active",
            "sedementary",
            "light",
            "moderate",
            "active",
        ]

        for activity_level in activity_levels:
            with self.subTest(activity_level=activity_level):
                profile = SimpleNamespace(
                    age=30,
                    gender="female",
                    height=165,
                    weight=60,
                    activity_level=activity_level,
                )
                self.assertGreater(
                    daily_requirement(profile)["calories_target"],
                    0,
                )


class ProfileFormCSRFTests(TestCase):
    def test_profile_form_accepts_its_rendered_csrf_token(self):
        user = User.objects.create_user(
            username="profile-user",
            email="profile@example.com",
            password="Valid!Passphrase_9284",
        )
        client = Client(enforce_csrf_checks=True)
        client.force_login(user)

        page = client.get(reverse("complete_profile"))
        match = re.search(
            r'name="csrfmiddlewaretoken" value="([^"]+)"',
            page.content.decode(),
        )
        self.assertIsNotNone(match)

        response = client.post(reverse("complete_profile"), {
            "csrfmiddlewaretoken": match.group(1),
            "age": "30",
            "gender": "female",
            "height": "165",
            "weight": "60",
            "activity_level": "sedentary",
            "fitness_goal": "maintain",
        })

        self.assertRedirects(
            response,
            reverse("dashboard"),
            fetch_redirect_response=False,
        )


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class EmailOTPAuthenticationTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def request_code(self, email):
        response = self.client.post(reverse("email_otp"), {"email": email})
        self.assertRedirects(
            response,
            reverse("verify_email_otp"),
            fetch_redirect_response=False,
        )
        self.assertEqual(len(mail.outbox), 1)
        return re.search(r"\b\d{6}\b", mail.outbox[0].body).group()

    def test_new_email_is_registered_only_after_valid_otp(self):
        code = self.request_code("new.person@example.com")
        self.assertFalse(User.objects.filter(
            email="new.person@example.com"
        ).exists())

        response = self.client.post(reverse("verify_email_otp"), {
            "code": code,
        })

        user = User.objects.get(email="new.person@example.com")
        self.assertRedirects(
            response,
            reverse("after_login"),
            fetch_redirect_response=False,
        )
        self.assertEqual(str(self.client.session["_auth_user_id"]), str(user.pk))
        self.assertFalse(user.has_usable_password())

    def test_existing_email_can_login_with_otp(self):
        user = User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="Valid!Passphrase_9284",
        )
        code = self.request_code("EXISTING@example.com")

        response = self.client.post(reverse("verify_email_otp"), {
            "code": code,
        })

        self.assertRedirects(
            response,
            reverse("after_login"),
            fetch_redirect_response=False,
        )
        self.assertEqual(str(self.client.session["_auth_user_id"]), str(user.pk))
        self.assertEqual(User.objects.filter(
            email__iexact="existing@example.com"
        ).count(), 1)

    def test_invalid_otp_does_not_create_user(self):
        self.request_code("new.person@example.com")

        response = self.client.post(reverse("verify_email_otp"), {
            "code": "000000",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "That code is incorrect.")
        self.assertFalse(User.objects.filter(
            email="new.person@example.com"
        ).exists())
