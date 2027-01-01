
from django.db import models
from django.conf import settings


class Food(models.Model):

    name = models.CharField(max_length=100, unique=True)

    # Nutritional values per 100 grams
    calories_per_100g = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    protein_per_100g = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    carbs_per_100g = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    fats_per_100g = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    fiber_per_100g = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    # Nutritional values per 1 piece
    calories_per_piece = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True
    )

    protein_per_piece = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True
    )

    carbs_per_piece = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True
    )

    fats_per_piece = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True
    )

    fiber_per_piece = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True
    )

    def __str__(self):
        return self.name


class MealEntry(models.Model):

    UNIT_CHOICES = [
        ('piece', 'Piece'),
        ('grams', 'Grams'),
    ]

    MEAL_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snacks', 'Snacks'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.CASCADE
    )

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unit = models.CharField(
        max_length=10,
        choices=UNIT_CHOICES,
        default='grams'
    )

    meal_type = models.CharField(
        max_length=20,
        choices=MEAL_CHOICES,
        default='snacks'
    )

    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.food} - {self.quantity}"


class AIFoodEntry(models.Model):

    MEAL_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snacks', 'Snacks'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    food_name = models.CharField(max_length=200)

    quantity_grams = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    calories = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    protein = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    carbs = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    fats = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    fiber = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    meal_type = models.CharField(
        max_length=20,
        choices=MEAL_CHOICES,
        default='snacks'
    )

    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.food_name}"
