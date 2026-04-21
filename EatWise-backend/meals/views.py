from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from django.conf import settings
import requests

from products.models import RecognizedProduct   # ✅ FIX: بدل RecognizedProduct / رجعت ابدله لأن ظهرت مشكلة
from .models import SavedRecipe
from accounts.models import UserProfile


# =========================
# 🧠 SPOONACULAR IMAGE HELPER
# =========================
def get_spoonacular_image(name: str):


    if not name:
        return ""

    name = name.lower().strip()

    image_map = {
        "apple": "https://spoonacular.com/cdn/ingredients_100x100/apple.jpg",
        "banana": "https://spoonacular.com/cdn/ingredients_100x100/banana.jpg",
        "milk": "https://spoonacular.com/cdn/ingredients_100x100/milk.png",
        "bread": "https://spoonacular.com/cdn/ingredients_100x100/bread.jpg",
    }

    return image_map.get(
        name,
        "https://spoonacular.com/cdn/ingredients_100x100/default.jpg"
    )
def _normalize_text(value) -> str:
    """Convert any value to a clean lowercase string."""
    if value is None:
        return ""
    return str(value).strip().lower()

# =========================
# 📌 GET PRODUCTS
# =========================
@api_view(["GET"])
@permission_classes([AllowAny])
def get_products(request):

    products = RecognizedProduct.objects.filter(status="confirmed")  # ✅ FIX

    data = []

    for p in products:
        nutrition = p.nutrition or {}

        data.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "image_url": p.image.image.url if p.image and p.image.image else get_spoonacular_image(p.name),
            "calories": nutrition.get("calories", 0),
            "protein": nutrition.get("protein", 0),
            "carbs": nutrition.get("carbs", 0),
            "fat": nutrition.get("fat", 0),
        })

    return Response(data)


# =========================
# 📌 CONFIRMED PRODUCTS
# =========================
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def confirmed_products(request):

    products = RecognizedProduct.objects.filter(status="confirmed")  # ✅ FIX

    data = []

    for p in products:
        nutrition = p.nutrition or {}

        data.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "image_url": p.image.image.url if p.image and p.image.image else get_spoonacular_image(p.name),
            "nutrition": {
                "calories": nutrition.get("calories", 0),
                "protein": nutrition.get("protein", 0),
                "carbs": nutrition.get("carbs", 0),
                "fat": nutrition.get("fat", 0),
            },
        })

    return Response(data)


# =========================
# 📌 MEAL NUTRITION
# =========================
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def meal_nutrition(request):

    ids = request.data.get("recognized_product_ids", [])

    if not isinstance(ids, list) or not ids:
        return Response({"error": "recognized_product_ids must be a list"}, status=400)

    products = RecognizedProduct.objects.filter(id__in=ids, status="confirmed")  # ✅ FIX - تابع للأعلى

    total = {
        "calories": 0,
        "protein": 0,
        "carbs": 0,
        "fat": 0,
    }

    items = []

    for p in products:
        nutrition = p.nutrition or {}

        total["calories"] += nutrition.get("calories", 0)
        total["protein"] += nutrition.get("protein", 0)
        total["carbs"] += nutrition.get("carbs", 0)
        total["fat"] += nutrition.get("fat", 0)

        items.append({
            "id": p.id,
            "name": p.name,
        })

    return Response({
        "calories": total["calories"],
        "macros": {
            "protein": total["protein"],
            "carbs": total["carbs"],
            "fat": total["fat"],
        },
        "items": items
    })


# =========================
# 📌 RECOMMENDATIONS (FIXED)
# =========================
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recommendations(request):

    """
    the strat of feature 4: Personalized recipe recommendations based on confirmed products.

    Hybrid AI:
    1) Content-based matching
    2) Rule-based filtering 
    3) Re-ranking
    """

    print("🔥 RECOMMENDATIONS CALLED")
    profile = UserProfile.objects.filter(user=request.user).first()

    goal = _normalize_text(getattr(profile, "health_goal", ""))
    condition = _normalize_text(getattr(profile, "health_condition", ""))
    preference = _normalize_text(
        getattr(profile, "preference", "")
        or getattr(profile, "dietary_preference", "")
        or getattr(profile, "diet_preference", "")
    )
    allergies_text = _normalize_text(
        getattr(profile, "allergies", "")
        or getattr(profile, "allergy", "")
    )
    goal_map = {
        "weight loss": "cutting",
        "maintain": "maintain",
        "muscle gain": "bulking",
    }
    goal = goal_map.get(goal, goal)

    condition_map = {
        "none": "",
        "diabetes": "diabetes",
        "blood pressure": "blood pressure",
        "heart disease": "heart disease",
    }
    condition = condition_map.get(condition, condition)

    allergy_alias_map = {
        "egg": "egg",
        "eggs": "egg",
        "peanut": "peanut",
        "peanuts": "peanut",
        "dairy": "dairy",
        "milk": "dairy",
        "gluten": "gluten",
        "shellfish": "seafood",
        "seafood": "seafood",
        "soy": "soy",
    }

    allergy_keywords = [
        allergy_alias_map.get(a.strip().lower(), a.strip().lower())
        for a in allergies_text.split(",")
        if a.strip()
    ]

    ids_param = request.GET.get("ids", "")

    # ✅ FIX: استخدام Product
    if ids_param:
        ids = [int(i) for i in ids_param.split(",") if i.strip().isdigit()]
        products = RecognizedProduct.objects.filter(id__in=ids, status="confirmed")
    else:
        products = RecognizedProduct.objects.filter(status="confirmed")

    product_names = [p.name.lower().strip() for p in products if p.name]

    print("PRODUCTS USED:", product_names)

    if not product_names:
        return Response({"recommended_recipes": []})

    # Spoonacular API
    url = "https://api.spoonacular.com/recipes/findByIngredients"
# Content-based from user products
    params = {
        "ingredients": ",".join(product_names),
        "number": 5,
        "ranking": 1,
        "ignorePantry": True,
        "apiKey": settings.SPOONACULAR_API_KEY
    }

    try:
        response = requests.get(url, params=params)
        data = response.json()
        print("API RESPONSE:", data)

    except Exception as e:
        return Response({"error": str(e)}, status=500)

    results = []

    for r in data:
        info_url = f"https://api.spoonacular.com/recipes/{r.get('id')}/information"

        info_params = {
            "includeNutrition": True,
            "apiKey": settings.SPOONACULAR_API_KEY
        }

        try:
            info_response = requests.get(info_url, params=info_params)
            info = info_response.json()
        except Exception:
            info = {}

        nutrients = info.get("nutrition", {}).get("nutrients", [])

        def get_nutrient_value(name):
            for n in nutrients:
                if n.get("name") == name:
                    return n.get("amount", 0)
            return 0


        used_ingredients = [i.get("name", "") for i in r.get("usedIngredients", [])]
        missed_ingredients = [i.get("name", "") for i in r.get("missedIngredients", [])]
        unused_ingredients = [i.get("name", "") for i in r.get("unusedIngredients", [])]

        recipe_text = " ".join([
            str(r.get("title", "")),
            " ".join(used_ingredients),
            " ".join(missed_ingredients),
            " ".join(unused_ingredients),
            str(info.get("instructions", "")),
        ]).lower()

        matched_allergies = [a for a in allergy_keywords if a in recipe_text]
# rule-based remove any recipes with allergy/sugar/salt
        if matched_allergies:
            print("🚫 FILTERED BY ALLERGY:", r.get("title"), matched_allergies)
            continue

        calories_value = get_nutrient_value("Calories")
        fat_value = get_nutrient_value("Fat")
## remove any recipes thats have high sugar by using these words
        if condition == "diabetes":
            diabetes_risky_keywords = ["sugar", "syrup", "jam", "candy"]
            if any(keyword in recipe_text for keyword in diabetes_risky_keywords):
                print("🚫 FILTERED BY CONDITION:", r.get("title"), "diabetes")
                continue
## same but for salt 
        if condition in ["blood pressure", "hypertension"]:
            pressure_risky_keywords = ["salt", "soy sauce", "sausage"]
            if any(keyword in recipe_text for keyword in pressure_risky_keywords):
                print("🚫 FILTERED BY CONDITION:", r.get("title"), condition)
                continue
## same but for fat more than 2 or calories more than 600
        if condition == "heart disease":
            if fat_value > 20 or calories_value > 600:
                print("🚫 FILTERED BY CONDITION:", r.get("title"), "heart disease")
                continue

        results.append({

            
            "recipe": r.get("title"),
            "image": r.get("image"),
            "ingredients": [
                i.get("name") for i in r.get("usedIngredients", [])
            ],
            "calories_estimate": get_nutrient_value("Calories"),
            "protein": get_nutrient_value("Protein"),
            "fat": get_nutrient_value("Fat"),
            "carbs": get_nutrient_value("Carbohydrates"),
            "instructions": info.get("instructions", ""),
        })
        ## Rule-Based Re-Ranking job: sorting the rcipes with their calories based on goal
    if goal in ["cutting", "weight loss", "weight_loss", "lose weight"]:
        results.sort(key=lambda x: x.get("calories_estimate", 0))

    elif goal in ["bulking", "weight gain", "weight_gain", "gain weight", "gain muscle"]:
        results.sort(key=lambda x: x.get("calories_estimate", 0), reverse=True)
    return Response({
        "products_used": product_names,
        "recommended_recipes": results
    })


# =========================
# 📌 SAVE RECIPE
# =========================
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def save_recipe(request):

    recipe_name = request.data.get("recipe_name", "")

    if not recipe_name:
        return Response({"error": "recipe_name is required"}, status=400)

    SavedRecipe.objects.create(
        user=request.user,
        recipe_name=recipe_name,
        calories=request.data.get("calories", 0),
        protein=request.data.get("protein", 0),
        carbs=request.data.get("carbs", 0),
        fat=request.data.get("fat", 0),
        instructions=request.data.get("instructions", ""),
        image_url=request.data.get("image_url", ""),
    )

    return Response({"message": "Recipe saved"})


# =========================
# 📌 SAVED RECIPES
# =========================
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_saved_recipes(request):

    recipes = SavedRecipe.objects.filter(user=request.user)

    return Response([
        {
            "id": r.id,
            "recipe_name": r.recipe_name,
            "calories": r.calories,
            "protein": r.protein,
            "carbs": r.carbs,
            "fat": r.fat,
            "instructions": r.instructions,
            "image_url": r.image_url,
        }
        for r in recipes
    ])


# =========================
# 📌 DELETE SAVED RECIPE
# =========================
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_saved_recipe(request, meal_id):
    try:
        # نبحث عن الوجبة التي تخص المستخدم الحالي فقط لضمان الأمان
        recipe = SavedRecipe.objects.get(id=meal_id, user=request.user)
        recipe.delete()
        return Response({"message": "Recipe deleted successfully"}, status=204)
    except SavedRecipe.DoesNotExist:
        return Response({"error": "Recipe not found"}, status=404)