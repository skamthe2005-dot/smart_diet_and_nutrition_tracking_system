
import ollama
import json
from io import BytesIO


MODEL_NAME = "qwen2.5vl:3b"


def recognize_food(image):

    # Convert PIL image into bytes
    image = image.convert("RGB")

    image.thumbnail((1024, 1024))

    image_buffer = BytesIO()
    image.save(image_buffer, format="JPEG", quality=90)

    image_bytes = image_buffer.getvalue()

    prompt = """
    Analyze this food image for a diet tracking application.

    Identify every clearly visible food item.

    Estimate the edible portion of each food item in grams.

    Estimate the following nutritional values for that
    estimated quantity:

    1. Calories in kcal
    2. Protein in grams
    3. Carbohydrates in grams
    4. Fat in grams
    5. Fiber in grams

    Consider typical preparation methods and visible ingredients.
    Do not assume hidden ingredients with certainty.

    Return ONLY valid JSON in this format:

    {
      "food_items": [
        {
          "food_name": "Cooked rice",
          "quantity_grams": 150,
          "calories": 195,
          "protein": 4,
          "carbs": 42,
          "fats": 0.5,
          "fiber": 0.6
        }
      ]
    }

    Rules:
    - Return estimated values for the visible portion.
    - All nutrition values must correspond to the estimated grams.
    - All numeric values must be non-negative.
    - Do not return explanations outside JSON.
    - If food is not identifiable, return an empty food_items list.
    """

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
                "images": [image_bytes]
            }
        ],
        format="json",
        options={
            "temperature": 0
        }
    )

    result = json.loads(response.message.content)

    food_items = result.get("food_items", [])

    if not isinstance(food_items, list):
        raise ValueError("Invalid AI response")

    predictions = []

    for item in food_items:

        quantity = float(item["quantity_grams"])

        if quantity <= 0 or quantity > 5000:
            continue

        prediction = {
            "food": str(item["food_name"]),
            "quantity_grams": quantity,
            "calories": max(0, float(item["calories"])),
            "protein": max(0, float(item["protein"])),
            "carbs": max(0, float(item["carbs"])),
            "fats": max(0, float(item["fats"])),
            "fiber": max(0, float(item["fiber"]))
        }

        predictions.append(prediction)

    if not predictions:
        raise ValueError("No recognizable food found.")

    return predictions
