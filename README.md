NutriTrack – Smart Diet and Nutrition Tracking System

NutriTrack is a Django-based web application that helps users monitor their daily food intake, calculate personalized calorie and protein requirements, and track progress toward their fitness goals. It supports both manual meal logging (from an 85-item nutrition database) and AI-assisted food recognition using a local Vision-Language Model (`qwen2.5vl:3b` via Ollama).



Project Objectives

1.Personalized Nutrition Planning: Calculate each user's BMR (Basal Metabolic Rate), TDEE (Total Daily Energy Expenditure), and daily calorie/protein targets using the Mifflin-St Jeor equation based on age, gender, height, weight, and activity level.
2. Accurate Daily Food Tracking: Enable users to log daily meals by grams or piece using a searchable food catalog and automatically compute calories, protein, carbohydrates, fats, and fiber.
3.AI-Assisted Meal Logging: Allow users to upload meal photos and identify visible food items along with estimated portion sizes and nutritional values using a local Ollama vision model (`qwen2.5vl:3b`).
4. Secure User Authentication: Implement account registration with hashed Email OTP verification (with expiry, attempt limits, and resend cooldown), secure password hashing, CSRF protection, and OTP-based password reset.
5. Clear Visual Monitoring:Provide an intuitive, responsive dashboard showing daily calorie and protein progress rings, macro summaries, energy requirements, and today's meal history (both manual and AI-detected entries).
6. Data Privacy & Maintainability:Keep sensitive email credentials in environment variables (`.env`), run AI inference locally without exposing meal images to paid third-party APIs, and follow Django's modular MVT architecture.



 Key Features

Landing & About Pages: Clean introduction to NutriTrack and quick navigation to sign up or log in.
Email OTP Signup & Password Reset: 6-digit OTP sent via Gmail SMTP, hashed before storage, valid for 5 minutes with a 60-second resend cooldown and 5-attempt limit.
User Profile Management: Complete profile onboarding (body metrics + password setup), view profile, and update metrics with automatic target recalculation.
Dashboard: Displays daily calories, protein, carbohydrates, fats, fiber, remaining targets, BMR, TDEE, and today's food history (Manual & AI Detected).
Manual Food Entry: Searchable combobox supporting both typing and dropdown selection across **85 food items** (including per-100g and per-piece nutrition for all fruits).
AI Food Scanner: Validates uploaded images (`PIL`), resizes them for faster inference, and estimates nutrition using Ollama (`qwen2.5vl:3b`).

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, Django 6.1.4 |
| Database | SQLite (`db.sqlite3`) |
| Frontend | HTML5, CSS3, JavaScript |
| Email Service | Gmail SMTP (`python-dotenv` for `.env` config) |
| AI Vision Model | Ollama (`qwen2.5vl:3b`) + Pillow (`PIL`) |

---

## Project Structure


Smart_diet_and _nutrition_tracking_system/
├── accounts/      # Auth, OTP, password reset, profiles, BMR/TDEE, dashboard
├── config/        # Django settings, root URLs, WSGI/ASGI
├── nutrition/     # Food catalog, MealEntry, AIFoodEntry, AI food recognition
├── db.sqlite3     # SQLite database
├── manage.py
└── README.md


Running Locally

1. Activate virtual environment:
   powershell
   .\venv\Scripts\Activate.ps1
   
2. Configure `.env` file (in the project root) with Gmail SMTP credentials:
   env
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   
3. Apply migrations (if needed) & run the server:
   powershell
   python manage.py migrate
   python manage.py runserver
   
4. Optional — Enable AI Food Scanner:
   Ensure [Ollama](https://ollama.com/) is installed and running locally with the model pulled:
   powershell
   ollama pull qwen2.5vl:3b
   
5. Open `http://127.0.0.1:8000/` in your browser.
