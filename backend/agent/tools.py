import os
import requests
from dotenv import load_dotenv

load_dotenv()
SPOONACULAR_KEY = os.getenv("SPOONACULAR_API_KEY")

BASE_URL = "https://api.spoonacular.com"

def get_recipes(ingredient, count=3):
    """Fetch clean, readable recipes from Spoonacular"""
    try:
        url = f"https://api.spoonacular.com/recipes/complexSearch"
        params = {
            "query": ingredient,
            "number": count,
            "addRecipeInformation": True,
            "fillIngredients": True,
            "apiKey": SPOONACULAR_KEY
        }
        res = requests.get(url, params=params)
        data = res.json()

        clean_recipes = []
        for recipe in data.get("results", []):
            # Extract readable info
            title = recipe.get("title", "Untitled Recipe")
            image = recipe.get("image", "")
            time = recipe.get("readyInMinutes", "N/A")

            # Get only 3 main ingredients, skip garbage words
            ingredients = []
            for ing in recipe.get("extendedIngredients", [])[:5]:
                name = ing.get("nameClean") or ing.get("original") or ""
                if name and not any(bad in name.lower() for bad in ["leftover", "optional", "taste"]):
                    ingredients.append(name)

            # Identify basic diet tags
            diets = recipe.get("diets", [])
            diet = ", ".join(diets) if diets else "General"

            # Add summary fallback
            summary = recipe.get("summary", "")
            if summary:
                summary = summary.replace("<b>", "").replace("</b>", "").split(".")[0] + "."

            clean_recipes.append({
                "title": title,
                "image": image,
                "time": time,
                "diet": diet,
                "ingredients": ingredients or ["N/A"],
                "summary": summary
            })

        return clean_recipes or [{"title": f"No {ingredient} recipes found."}]
    except Exception as e:
        print("Error fetching recipes:", e)
        return [{"title": "Error fetching recipes"}]


def get_substitutes(ingredient):
    url = f"{BASE_URL}/food/ingredients/substitutes"
    params = {"ingredientName": ingredient, "apiKey": SPOONACULAR_KEY}
    res = requests.get(url, params=params).json()
    return res.get("substitutes", ["No substitutes found."])


def get_healthy_recipes(ingredient, diet="vegan"):
    url = f"{BASE_URL}/recipes/complexSearch"
    params = {
        "query": ingredient,
        "diet": diet,
        "number": 3,
        "apiKey": SPOONACULAR_KEY,
        "addRecipeInformation": True
    }
    res = requests.get(url, params=params)
    data = res.json().get("results", [])

    recipes = []
    for item in data:
        recipes.append({
            "title": item.get("title"),
            "diet": diet,
            "time": item.get("readyInMinutes"),
            "ingredients": [ing.get("name") for ing in item.get("extendedIngredients", [])],
            "image": item.get("image")
        })
    return recipes
