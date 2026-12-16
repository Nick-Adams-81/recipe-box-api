from flask import Blueprint, current_app
from app.extensions import cache
from flask import  g, jsonify, request
from app.auth_helpers import token_required, recipe_to_dict
# from app.db import get_db
from app.services.recipe_service import (get_all_recipes, 
                                         get_recipe_by_id, 
                                         create_recipe_for_user, 
                                         update_recipe_for_user, 
                                         delete_recipe_for_user,
                                         set_recipe_rating
                                         )
from app.extensions import limiter
import asyncio
import httpx
import time

recipes_bp = Blueprint("recipes", __name__)

# @recipes_bp.get("/")
# def hello():
#     return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@recipes_bp.get("/")
@token_required
@cache.cached(timeout=180)
def list_recipes():
    recipes = get_all_recipes()
    return jsonify(recipes)

@recipes_bp.get("/<int:recipe_id>")
@token_required
def get_recipe(recipe_id):
    user_id = g.user_id
    role = g.role

    row = get_recipe_by_id(recipe_id)

    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    if row.is_public == 1:
        return jsonify(recipe_to_dict(row)), 200

    if row.owner.id != user_id and role != "admin":
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403
    return jsonify(recipe_to_dict(row)), 200

@recipes_bp.post("/")
@token_required
def create_recipe():

    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    user_id = g.user_id
    row = create_recipe_for_user(user_id, data)

    if row is None:
        return jsonify({"error": "A recipe with that title already exists"}), 409
    cache.clear()
    return jsonify(recipe_to_dict(row)), 201
    
@recipes_bp.patch("/<int:recipe_id>")
@token_required
def update_recipe(recipe_id):
        # db = get_db()

        # user_id = g.user_id
        # role = g.role

        # recipe = db.execute(
        #     "SELECT * FROM recipes where id = ?",
        #     (recipe_id,)
        # ).fetchone()

        # if recipe is None:
        #     return jsonify({"Error": "recipe not found"}), 404
        # if recipe["owner_id"] != user_id and role != "admin":
        #     return jsonify({"error": "forbidden: you do not own this recipe"}), 403

        # data = request.get_json(silent=True)
        # if not data:
        #     return jsonify({"error": "a JSON body is required"}), 400
        # fields, values = [], []
        # for column in ("title", "ingredients", "instructions"):
        #     if column in data:
        #         fields.append(f"{column} = ?")
        #         values.append(data[column])
        # if "is_public" in data:
        #     fields.append("is_public = ?")
        #     values.append(1 if data["is_public"] else 0)
        # if not fields:
        #     return jsonify({"error": "nothing to update"}), 400
        # values.append(recipe_id)

        # try:
        #     cur = db.execute(
        #         f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        #     )
        #     db.commit()
        # except sqlite3.IntegrityError:
        #     return jsonify({"error": "a recipe with that title already exists"}), 409
        # if cur.rowcount == 0:
        #     return jsonify({"error": "recipe not found"}), 404
        # row = db.execute(
        #     "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        # ).fetchone()
        # return jsonify(recipe_to_dict(row))
        user_id = g.user_id
        data = request.get_json(silent=True)
        if not data:
             return jsonify({"error": "a JSON body is required"}), 400
        updateable_fields = ("title", "ingredients", "instructions", "is_public")
        if not any(field in data for field in updateable_fields):
             return jsonify({"error": "nothing to update"}), 400
        
        recipe = update_recipe_for_user(user_id, recipe_id, data)
        if recipe is None:
             return jsonify({"error": "recipe not found"}), 404
        return jsonify(recipe_to_dict(recipe)), 200

@recipes_bp.delete("/<int:recipe_id>")
@token_required
def delete_recipe(recipe_id):
     user_id = g.user_id
     deleted = delete_recipe_for_user(user_id, recipe_id)

     if deleted is None:
          return jsonify({"error": "recipe not found"}), 404
     return "", 204

        # db = get_db()
        # user_id = g.user_id
        # role = g.role

        # recipe = db.execute(
        #     "SELECt * FROM recipes WHERE id = ?",
        #     (recipe_id,)
        # ).fetchone()

        # if recipe is None:
        #     return jsonify({"error": "recipe not found"}), 404
        # if recipe["owner_id"] != user_id and role != "admin":
        #     return jsonify({"error": "forbidden: you do not own this recipe"}), 403

        # cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        # db.commit()
        # if cur.rowcount == 0:
        #     return jsonify({"error": "recipe not found"}), 404
        # return "", 204

@recipes_bp.put("/<int:recipe_id>/rating")
@token_required
@limiter.limit("5 per minute")
def add_recipe_rating(recipe_id):
    user_id = g.user_id

    data = request.get_json(silent=True) or {}
    rating = data.get("rating")
    comments = data.get("comments")

    if rating is None:
         return jsonify({"error": "rating is required"}), 400
    
    recipe = set_recipe_rating(user_id, recipe_id, rating, comments)
    return jsonify(recipe_to_dict(recipe, user_id)), 200

@recipes_bp.get("/debug/recipes/<int:recipe_id>/ratings")
@token_required
def debug_recipe_ratings(recipe_id):
    from app.models import Rating
    rows = Rating.query.filter_by(recipe_id=recipe_id).all()
    return jsonify([
        {"id": r.id, "recipe_id": r.recipe_id, "owner_id": r.owner_id, "rating": r.rating}
        for r in rows
    ])


@recipes_bp.get("/async-test")
async def async_test():
    base_url = current_app.config["SLOW_SERVICE_BASE_URL"]
    async with httpx.AsyncClient(base_url=base_url) as client:
        response1 = client.get("/nutrition/rice")
        response2 = client.get("/nutrition/rice")
        response3 = client.get("/nutrition/rice")

        responses = await asyncio.gather(response1, response2, response3)
    return jsonify({
         "results": [r.text for r in responses]
    })