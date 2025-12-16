from flask import Flask, request, jsonify
from flask_cors import CORS
from agent.recipe_agent import run_recipe_agent
from agent.memory import clear_memory, conversation_history, get_context

app = Flask(__name__)
CORS(app)

# ----------------------------
# ROUTE: GENERATE RECIPE
# ----------------------------
@app.route('/generate', methods=['POST'])
def generate_recipe():
    data = request.get_json()
    user_prompt = data.get("prompt", "")

    try:
        result = run_recipe_agent(user_prompt)
        return jsonify({"response": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ----------------------------
# ROUTE: CLEAR MEMORY
# ----------------------------
@app.route('/clear', methods=['POST'])
def clear_memory_route():
    clear_memory()
    return jsonify({"status": "memory cleared"})


# ----------------------------
# ROUTE: VIEW MEMORY LIST
# ----------------------------
@app.route('/memory', methods=['GET'])
def get_memory():
    return jsonify({"memory": conversation_history})


# ----------------------------
# ROUTE: VIEW RAW CONTEXT SENT TO LLM
# ----------------------------
@app.route("/context", methods=["GET"])
def view_context():
    """
    Shows the exact prompt that was sent to Groq (full LLM reasoning prompt).
    """
    try:
        with open("last_prompt.txt", "r", encoding="utf-8") as f:
            content = f.read()
        return jsonify({"prompt_sent_to_groq": content})
    except FileNotFoundError:
        return jsonify({"prompt_sent_to_groq": "No prompt generated yet."})

# ----------------------------
# ROUTE: VIEW LAST USER PROMPT
# ----------------------------
@app.route("/prompt", methods=["GET"])
def view_last_prompt():
    try:
        with open("last_prompt.txt", "r", encoding="utf-8") as f:
            content = f.read()
        return jsonify({"prompt": content})
    except FileNotFoundError:
        return jsonify({"prompt": "No prompt generated yet."})


# ----------------------------
# HEALTH CHECK / HOME
# ----------------------------
@app.route('/')
def home():
    return jsonify({"message": "Recipe Generator API is running!"})


if __name__ == "__main__":
    app.run(debug=True)
