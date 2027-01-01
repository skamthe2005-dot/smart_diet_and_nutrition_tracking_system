
from PIL import Image
from nutrition.ai.food_recognition import recognize_food

image = Image.open("test_food.jpg")

result = recognize_food(image)

for item in result:
    print(item)