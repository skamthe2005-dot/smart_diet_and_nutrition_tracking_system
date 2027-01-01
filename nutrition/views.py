from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from decimal import Decimal, InvalidOperation
from django.http import Http404
from .models import Food, MealEntry


@login_required
def add_food(request):

    foods = Food.objects.all().order_by('name')

    if request.method == "POST":

        # Get selected values from HTML form
        food_id = request.POST.get("food")
        quantity = request.POST.get("quant")
        unit = request.POST.get("quant-type")

        # Find selected food in database
        if not food_id or not food_id.isdecimal():
            raise Http404

        selected_food = get_object_or_404(Food, id=food_id)

        # Convert quantity into Decimal
        try:
            quantity = Decimal(quantity)

            if not quantity.is_finite() or quantity <= 0:
                raise ValueError

        except (InvalidOperation, TypeError, ValueError):
            return render(request, "add_food.html", {
                "food": foods,
                "error": "Please enter a valid quantity."
            })

        # Check selected unit
        if unit not in ["grams", "piece"]:
            return render(request, "add_food.html", {
                "food": foods,
                "error": "Please select a valid unit."
            })

        # Save food entry in database
        MealEntry.objects.create(
            user=request.user,
            food=selected_food,
            quantity=quantity,
            unit=unit
        )

        # Return to dashboard
        return redirect("dashboard")

    return render(request, "add_food.html", {"food": foods})
