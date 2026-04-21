import requests
from decouple import config

SPOONACULAR_API_KEY = config("SPOONACULAR_API_KEY", default="")


def get_product_nutrition_by_name(food_name):
    if not SPOONACULAR_API_KEY:
        print("SPOONACULAR API KEY NOT FOUND")
        return None

    print("SEARCHING NUTRITION FOR:", food_name)

    search_url = "https://api.spoonacular.com/food/ingredients/search"
    search_params = {
        "apiKey": SPOONACULAR_API_KEY,
        "query": food_name,
        "number": 1,
    }

    try:
        search_response = requests.get(search_url, params=search_params, timeout=10)
    except Exception as e:
        print("SPOONACULAR INGREDIENT SEARCH FAILED FOR", food_name, ":", str(e))
        return None

    if search_response.status_code != 200:
        print("SPOONACULAR SEARCH STATUS FOR", food_name, ":", search_response.status_code)
        print("SPOONACULAR SEARCH RESPONSE:", search_response.text)
        return None

    search_data = search_response.json()
    results = search_data.get("results", [])

    if not results:
        print("NO SPOONACULAR INGREDIENT FOUND FOR:", food_name)
        return None

    ingredient_id = results[0].get("id")
    if not ingredient_id:
        print("NO INGREDIENT ID FOUND FOR:", food_name)
        return None

    info_url = f"https://api.spoonacular.com/food/ingredients/{ingredient_id}/information"
    info_params = {
        "apiKey": SPOONACULAR_API_KEY,
        "amount": 100,
        "unit": "g",
    }

    try:
        info_response = requests.get(info_url, params=info_params, timeout=10)
    except Exception as e:
        print("SPOONACULAR INGREDIENT INFO FAILED FOR", food_name, ":", str(e))
        return None

    if info_response.status_code != 200:
        print("SPOONACULAR INFO STATUS FOR", food_name, ":", info_response.status_code)
        print("SPOONACULAR INFO RESPONSE:", info_response.text)
        return None

    info_data = info_response.json()
    nutrients = info_data.get("nutrition", {}).get("nutrients", [])

    def nutrient_value(possible_names):
        for nutrient in nutrients:
            n_name = str(nutrient.get("name", "")).strip().lower()
            if n_name in [p.lower() for p in possible_names]:
                try:
                    return float(nutrient.get("amount", 0))
                except (TypeError, ValueError):
                    return 0.0
        return 0.0

    result = {
        "calories": nutrient_value(["Calories"]),
        "protein": nutrient_value(["Protein"]),
        "carbs": nutrient_value(["Carbohydrates", "Net Carbohydrates"]),
        "fat": nutrient_value(["Fat"]),
        "sugar": nutrient_value(["Sugar"]),
        "fiber": nutrient_value(["Fiber"]),
    }

    print("NUTRITION RESULT FOR", food_name, ":", result)
    return result


def _extract_ingredients_from_meal(meal):
    """
    TheMealDB stores ingredients in fields like:
    strIngredient1, strIngredient2, ..., strIngredient20
    """
    ingredients = []

    for i in range(1, 21):
        key = f"strIngredient{i}"
        value = meal.get(key)

        if value and str(value).strip():
            ingredients.append(str(value).strip().lower())

    return ingredients


def _estimate_recipe_nutrition(ingredients):
    """
    Simple estimated nutrition based on ingredient count.
    This is not medically exact; it is only a lightweight estimate
    to support the recommendation logic in the graduation project.
    """
    count = len(ingredients)

    calories = count * 80
    protein = count * 3
    carbs = count * 8
    fat = count * 2
    sugar = count * 2
    fiber = count * 1.5

    return {
        "calories_estimate": calories,
        "protein": protein,
        "carbs": carbs,
        "fat": fat,
        "sugar": sugar,
        "fiber": fiber,
    }


def _detect_allergens(ingredients):
    allergens = []

    allergy_map = {
        "dairy": [
            "milk", "cheese", "butter", "cream", "yogurt", "greek yogurt",
            "cream cheese", "mozzarella", "cheddar", "parmesan",
            "chobani yogurt", "non-fat milk", "vanilla almond milk",
            "silk almond milk", "evaporated milk"
        ],
        "gluten": [
            "bread", "flour", "pasta", "wheat", "breadcrumbs",
            "toast", "oatmeal", "old-fashioned oatmeal", "cracker", "cake"
        ],
        "peanut": [
            "peanut", "peanut butter"
        ],
        "egg": [
            "egg", "eggs", "egg whites", "egg yolk", "mayonnaise"
        ],
        "seafood": [
            "shrimp", "prawn", "fish", "salmon", "tuna", "crab", "lobster"
        ],
        "soy": [
            "soy", "soy milk", "soy sauce", "tofu"
        ],
    }

    joined_ingredients = " | ".join([str(i).strip().lower() for i in ingredients])

    for allergen, keywords in allergy_map.items():
        if any(keyword in joined_ingredients for keyword in keywords):
            allergens.append(allergen)

    return allergens


def _detect_preference(ingredients):
    """
    Simple preference tagging.
    """
    meat_keywords = [
        "chicken", "beef", "lamb", "meat", "turkey",
        "fish", "shrimp", "prawn", "tuna", "salmon"
    ]

    if any(k in ingredients for k in meat_keywords):
        return "high-protein"

    return "vegetarian"


def _normalize_mealdb_recipe(meal):
    ingredients = _extract_ingredients_from_meal(meal)
    nutrition = _estimate_recipe_nutrition(ingredients)

    return {
        "recipe": meal.get("strMeal", "Unknown Recipe"),
        "ingredients": ingredients,
        "calories_estimate": nutrition["calories_estimate"],
        "protein": nutrition["protein"],
        "carbs": nutrition["carbs"],
        "fat": nutrition["fat"],
        "sugar": nutrition["sugar"],
        "fiber": nutrition["fiber"],
        "preference": _detect_preference(ingredients),
        "allergens": _detect_allergens(ingredients),
        "instructions": meal.get("strInstructions", ""),
        "image": meal.get("strMealThumb", ""),
        "source": meal.get("strSource", ""),
    }


def get_recipe_recommendations_by_ingredients(ingredients):
    """
    Use Spoonacular to fetch recipe recommendations by ingredients.
    Returns recipes normalized into the structure expected by our hybrid AI logic.
    """

    if not ingredients:
        return []

    if not SPOONACULAR_API_KEY:
        print("SPOONACULAR API KEY NOT FOUND")
        return []

    url = "https://api.spoonacular.com/recipes/complexSearch"

    params = {
        "apiKey": SPOONACULAR_API_KEY,
        "includeIngredients": ",".join(
            [str(i).strip().lower() for i in ingredients if str(i).strip()]
        ),
        "number": 10,
        "addRecipeInformation": True,
        "addRecipeNutrition": True,
        "addRecipeInstructions": True,
        "instructionsRequired": True,
        "fillIngredients": True,
    }

    print("SPOONACULAR REQUEST INGREDIENTS:", params["includeIngredients"])

    response = requests.get(url, params=params, timeout=20)

    if response.status_code != 200:
        print("SPOONACULAR STATUS:", response.status_code)
        print("SPOONACULAR RESPONSE:", response.text)
        return []

    data = response.json()
    results = data.get("results", [])

    normalized_recipes = []

    for recipe in results:
        ingredients_list = []

        for ing in recipe.get("usedIngredients", []):
            name = ing.get("name")
            if name:
                ingredients_list.append(str(name).strip().lower())

        for ing in recipe.get("missedIngredients", []):
            name = ing.get("name")
            if name:
                ingredients_list.append(str(name).strip().lower())

        # إزالة التكرار
        ingredients_list = list(dict.fromkeys(ingredients_list))

        print("SPOON INGREDIENTS FOR", recipe.get("title"), ":", ingredients_list)

        nutrients = recipe.get("nutrition", {}).get("nutrients", [])

        def nutrient_value(possible_names):
            for nutrient in nutrients:
                n_name = str(nutrient.get("name", "")).strip().lower()
                if n_name in [p.lower() for p in possible_names]:
                    try:
                        return float(nutrient.get("amount", 0))
                    except (TypeError, ValueError):
                        return 0.0
            return 0.0

        instructions_text = ""
        analyzed_instructions = recipe.get("analyzedInstructions", [])
        if analyzed_instructions and isinstance(analyzed_instructions, list):
            steps = analyzed_instructions[0].get("steps", [])
            if steps:
                instructions_text = "\n".join(
                    [f"{step.get('number', '')}. {step.get('step', '')}" for step in steps]
                )

        normalized_recipe = {
            "recipe": recipe.get("title", "Unknown Recipe"),
            "ingredients": ingredients_list,
            "calories_estimate": nutrient_value(["Calories"]),
            "protein": nutrient_value(["Protein"]),
            "carbs": nutrient_value(["Carbohydrates", "Net Carbohydrates"]),
            "fat": nutrient_value(["Fat"]),
            "sugar": nutrient_value(["Sugar"]),
            "fiber": nutrient_value(["Fiber"]),
            "preference": "",
            "allergens": [],
            "instructions": instructions_text,
            "image": recipe.get("image", ""),
            "source": recipe.get("sourceUrl", ""),
        }

        # detect allergens from ingredients locally for rule-based filtering
        normalized_recipe["allergens"] = _detect_allergens(ingredients_list)

        # detect preference locally
        normalized_recipe["preference"] = _detect_preference(ingredients_list)

        normalized_recipes.append(normalized_recipe)

    print("SPOONACULAR RECIPES COUNT:", len(normalized_recipes))
    return normalized_recipes