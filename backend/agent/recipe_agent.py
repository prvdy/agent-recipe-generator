from groq import Groq
import os, json
from dotenv import load_dotenv
from .tools import get_recipes, get_substitutes, get_healthy_recipes
from .memory import add_message, get_context
from .prompt_builder import build_prompt

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def run_recipe_agent(user_prompt):

    # Get memory context
    context = get_context()

    # Build clean readable prompt
    full_prompt = build_prompt(
        user_message=user_prompt,
        conversation_history=context
    )

    # Save prompt for /prompt and /context endpoints
    with open("last_prompt.txt", "w", encoding="utf-8") as f:
        f.write(full_prompt)

    # ---- CORE LLM CALL (CORRECTED!) ---- #
    reasoning = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a cooking assistant AI. Respond ONLY with JSON."},
            {"role": "user", "content": full_prompt}
        ],
        temperature=0
    )

    plan = reasoning.choices[0].message.content.strip()

    # Debug-safe JSON parsing
    try:
        action = json.loads(plan)
    except Exception as e:
        print("JSON Parse Error:", plan)
        return "Sorry, I couldn't understand the request."

    # ---- TOOL ROUTING ---- #
    if action.get("action") == "get_recipes":
        ingredient = action.get("ingredient", "chicken")
        count = action.get("count", 3)
        result = get_recipes(ingredient, count)

    elif action.get("action") == "get_substitutes":
        ingredient = action.get("ingredient", "cheese")
        result = {
            "ingredient": ingredient,
            "substitutes": get_substitutes(ingredient)
        }

    elif action.get("action") == "get_healthy_recipes":
        ingredient = action.get("ingredient", "tofu")
        diet = action.get("diet", "vegan")
        result = get_healthy_recipes(ingredient, diet)

    else:
        result = "I’m not sure what you mean."

    # Save memory
    add_message("user", user_prompt)
    add_message("assistant", str(result))

    return result


def clean_recipe_with_llm(recipe):
    prompt = f"""
    You are a recipe formatter AI.

    Convert the following raw recipe JSON into a clean, simple JSON object.

    Output format:
    {{
        "title": "",
        "time": 0,
        "diet": "",
        "ingredients": [],
        "image": ""
    }}

    STRICT RULES:
    - Respond ONLY with pure JSON.
    - No explanations.
    - No text before or after.
    - Keep ingredients clean and simple.

    Raw recipe:
    {recipe}
    """

    cleaned = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": prompt}],
        temperature=0
    )

    try:
        return json.loads(cleaned.choices[0].message.content)
    except:
        return {
            "title": "Unknown",
            "time": None,
            "ingredients": [],
            "diet": "none",
            "image": ""
        }
