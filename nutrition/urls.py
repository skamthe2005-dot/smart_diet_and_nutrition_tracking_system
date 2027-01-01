from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('add_food/',views.add_food,name="add_food"),
    path('ai-food-upload/', views.ai_food_upload, name='ai_food_upload'),
]