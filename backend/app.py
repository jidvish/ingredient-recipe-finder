from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# Path to your dataset
DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/recipes.json')

# Load recipes when the server starts
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    recipes = json.load(f)


@app.route('/')
def home():
    return jsonify({"message": "Recipe Finder API is running!"})


@app.route('/search', methods=['POST'])
def search_recipes():
    data = request.get_json()
    ingredients = data.get('ingredients', [])
    category = data.get('category', None)

    if not ingredients:
        return jsonify({"error": "No ingredients provided"}), 400

    # Normalize inputs
    ingredients = [i.lower().strip() for i in ingredients]

    results = []

    for recipe in recipes:
        recipe_ingredients = recipe.get('NER', [])
        if isinstance(recipe_ingredients, str):
            # In case some entries are strings instead of lists
            recipe_ingredients = recipe_ingredients.lower().replace('[','').replace(']','').replace("'", "").split(',')

        # Basic match score = how many ingredients overlap
        match_count = len(set(ingredients) & set([i.lower() for i in recipe_ingredients]))

        # If user picked a category (optional filter)
        genre = recipe.get('genre', '').lower()
        if category and category.lower() not in genre:
            continue

        if match_count > 0:
            results.append({
                "title": recipe.get('title'),
                "directions": recipe.get('directions', []),
                "ingredients": recipe_ingredients,
                "match_count": match_count
            })

    # Sort results by number of matching ingredients (descending)
    results = sorted(results, key=lambda x: x['match_count'], reverse=True)

    # Return top 10 results
    return jsonify(results[:10])


if __name__ == '__main__':
    app.run(debug=True)
