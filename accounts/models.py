from django.db import models
from django.contrib.auth.models import User

class userprofile(models.Model):
    gender_choices=[
        ('male','male'),
        ('female','female'),
        ('other','other'),
    ]
    activity_choices=[
        ('sedentary','sedentary'),
        ('lightly_active','light activity'),
        ('moderately_active','moderate activity'),
        ('very_active','very active')
    ]

    goal_choices=[
        ('weight_gain','weight_gain'),
        ('weight_loss','weight_loss'),
        ('maintain','maintain')
    ]

    user =models.OneToOneField(User,on_delete=models.CASCADE)
    age=models.PositiveIntegerField()
    gender=models.CharField(max_length=10,choices=gender_choices)
    height=models.FloatField(help_text="height in cm")
    weight=models.FloatField(help_text="weight in kg")
    activity_level=models.CharField(max_length=50,choices=activity_choices)
    fitness_goal = models.CharField(
        max_length=20,
        choices=goal_choices,
        default='maintenance'
    )
    is_verified=models.BooleanField(default=False)

    def __str__(self):
        return self.user.username



from django.db import models
from django.utils import timezone
from datetime import timedelta


class EmailOTP(models.Model):

    email = models.EmailField(unique=True)

    otp_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    attempts = models.PositiveIntegerField(default=0)

    def is_expired(self):
        expiry_time = self.created_at + timedelta(minutes=5)
        return timezone.now() > expiry_time

    def __str__(self):
        return self.email
