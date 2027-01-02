from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from decimal import Decimal, InvalidOperation
from .models import Food, MealEntry
from .ai.food_recognition import recognize_food
from PIL import Image, UnidentifiedImageError
from django.contrib import messages
from django.shortcuts import redirect
from .models import AIFoodEntry


@login_required
def add_food(request):

    foods = Food.objects.all().order_by('name')

    if request.method == "POST":

        # Get selected values from HTML form
        food_id = (request.POST.get("food") or "").strip()
        food_name = (request.POST.get("food_name") or "").strip()
        quantity = request.POST.get("quant")
        unit = request.POST.get("quant-type")

        # Find selected food in database (by id or exact typed name)
        selected_food = None
        if food_id.isdigit():
            selected_food = Food.objects.filter(id=int(food_id)).first()
        if selected_food is None and food_name:
            selected_food = Food.objects.filter(name__iexact=food_name).first()

        if selected_food is None:
            return render(request, "add_food.html", {
                "food": foods,
                "error": "Please select or type a valid food from the list."
            })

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






@login_required
def ai_food_upload(request):

    predictions = None
    error = None

    if request.method == "POST":

        uploaded_image = request.FILES.get("food_image")

        meal_type = request.POST.get(
            "meal_type", "snacks"
        )

        if meal_type not in [
            "breakfast", "lunch", "dinner", "snacks"
        ]:
            meal_type = "snacks"

        if not uploaded_image:
            error = "Please upload a food image."

        elif uploaded_image.size > 5 * 1024 * 1024:
            error = "Image size must be less than 5 MB."

        else:

            try:

                image = Image.open(uploaded_image)
                image.verify()

                uploaded_image.seek(0)

                image = Image.open(
                    uploaded_image
                ).convert("RGB")

                # AI prediction
                predictions = recognize_food(image)

                # Save every predicted food item
                for item in predictions:

                    AIFoodEntry.objects.create(
                        user=request.user,

                        food_name=item["food"],

                        quantity_grams=item["quantity_grams"],

                        calories=item["calories"],

                        protein=item["protein"],

                        carbs=item["carbs"],

                        fats=item["fats"],

                        fiber=item["fiber"],

                        meal_type=meal_type
                    )

                messages.success(
                    request,
                    "AI food prediction saved successfully!"
                )

                return redirect("dashboard")

            except (UnidentifiedImageError, OSError):

                error = "Invalid image. Please upload a valid JPG or PNG."

            except Exception as e:

                print("AI Recognition Error:", e)

                error = (
                    "Food recognition failed. "
                    "Check whether Ollama is running and try again."
                )

    return render(
        request,
        "ai_upload.html",
        {
            "predictions": predictions,
            "error": error
        }
    )
