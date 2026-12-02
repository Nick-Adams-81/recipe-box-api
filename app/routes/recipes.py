from flask import Blueprint
import sqlite3
from flask import  g, jsonify, request
from app.auth_helpers import token_required, recipe_to_dict
from app.db import get_db

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@recipes_bp.get("/")
@token_required
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])
    
@recipes_bp.get("/<int:recipe_id>")
@token_required
def get_recipe(recipe_id):
    db = get_db()
    user_id = g.user_id
    role = g.role

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    if row["is_public"] == 1:
        return jsonify(recipe_to_dict(row))

    if row["owner_id"] != user_id and role != "admin":
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403
    return jsonify(recipe_to_dict(row))

@recipes_bp.post("/")
@token_required
def create_recipe():

    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()

    user_id = g.user_id

    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user_id
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201
    
@recipes_bp.patch("/<int:recipe_id>")
@token_required
def update_recipe(recipe_id):
        db = get_db()

        user_id = g.user_id
        role = g.role

        recipe = db.execute(
            "SELECT * FROM recipes where id = ?",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            return jsonify({"Error": "recipe not found"}), 404
        if recipe["owner_id"] != user_id and role != "admin":
            return jsonify({"error": "forbidden: you do not own this recipe"}), 403

        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400
        fields, values = [], []
        for column in ("title", "ingredients", "instructions"):
            if column in data:
                fields.append(f"{column} = ?")
                values.append(data[column])
        if "is_public" in data:
            fields.append("is_public = ?")
            values.append(1 if data["is_public"] else 0)
        if not fields:
            return jsonify({"error": "nothing to update"}), 400
        values.append(recipe_id)

        try:
            cur = db.execute(
                f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        if cur.rowcount == 0:
            return jsonify({"error": "recipe not found"}), 404
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        return jsonify(recipe_to_dict(row))
    
@recipes_bp.delete("/<int:recipe_id>")
@token_required
def delete_recipe(recipe_id):

        db = get_db()
        user_id = g.user_id
        role = g.role

        recipe = db.execute(
            "SELECt * FROM recipes WHERE id = ?",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            return jsonify({"error": "recipe not found"}), 404
        if recipe["owner_id"] != user_id and role != "admin":
            return jsonify({"error": "forbidden: you do not own this recipe"}), 403

        cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "recipe not found"}), 404
        return "", 204
