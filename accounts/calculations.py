
def daily_requirement(profile):

    weight = float(profile.weight)
    height = float(profile.height)
    age = int(profile.age)
    gender = profile.gender.lower()
    activity_level = profile.activity_level.lower()

    # Calculate BMR
    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5

    elif gender == "female":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    else:
        raise ValueError("Invalid gender")

    # Calculate TDEE
    activity = {
        "sedentary": 1.2,
        "lightly_active": 1.375,
        "moderately_active": 1.55,
        "very_active": 1.725,
        "extra_active": 1.9,
        "sedementary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
    }

    multiplier = activity.get(activity_level)

    if multiplier is None:
        raise ValueError("Invalid activity level")

    tdee = bmr * multiplier

    # Default calorie target
    calories_target = tdee

    # Protein target: 1.6 grams per kg of body weight
    protein_target = weight * 1.6

    return {
        "bmr": round(bmr, 2),
        "tdee": round(tdee, 2),
        "calories_target": round(calories_target, 2),
        "protein_target": round(protein_target, 2)
    }


