from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class userprofile(models.Model):
    gender_choices = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    activity_choices = [
        ('sedentary', 'Sedentary (little or no exercise)'),
        ('lightly_active', 'Lightly Active (1-3 days/week)'),
        ('moderately_active', 'Moderately Active (3-5 days/week)'),
        ('very_active', 'Very Active (6-7 days/week)'),
    ]
    goal_choices = [
        ('weight_gain', 'Weight Gain'),
        ('weight_loss', 'Weight Loss'),
        ('maintain', 'Maintain Weight'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=gender_choices)
    height = models.FloatField(help_text="Height in cm")
    weight = models.FloatField(help_text="Weight in kg")
    activity_level = models.CharField(max_length=50, choices=activity_choices)
    fitness_goal = models.CharField(
        max_length=20,
        choices=goal_choices,
        default='maintain',
    )
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


class EmailOTP(models.Model):
    PURPOSE_SIGNUP = 'signup'
    PURPOSE_PASSWORD_RESET = 'password_reset'
    PURPOSE_CHOICES = [
        (PURPOSE_SIGNUP, 'Signup'),
        (PURPOSE_PASSWORD_RESET, 'Password Reset'),
    ]

    email = models.EmailField()
    purpose = models.CharField(
        max_length=20,
        choices=PURPOSE_CHOICES,
        default=PURPOSE_SIGNUP,
    )
    otp_hash = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    attempts = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['email', 'purpose'],
                name='unique_email_otp_purpose',
            )
        ]

    def is_expired(self):
        expiry_time = self.created_at + timedelta(minutes=5)
        return timezone.now() > expiry_time

    def __str__(self):
        return f"{self.email} ({self.purpose})"
