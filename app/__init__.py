"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, g, jsonify, request
import os
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
from pathlib import Path
from functools import wraps
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp
from app.db import get_db

class Config:
    DEBUG = False

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"

class TestingConfig(Config):
    DEBUG = False 

class ProductionConfig(Config):
    pass

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

db_name = os.environ.get("DB_NAME")
if not db_name:
    raise RuntimeError("db_name environment variable is required")
DATABASE = db_name


def create_app(config_name="development"):
    app = Flask(__name__)

    config_classes = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig
    }

    config_class = config_classes[config_name]
    app.config.from_object(config_class)

    JWT_SECRET = os.environ.get("JWT_SECRET")
    print(f"Debug JWT_SECRET in app.py: {JWT_SECRET}")
    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET is not set")
    app.config["JWT_SECRET"] = JWT_SECRET


    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()
        return app
    
    def token_required(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "auth token required"}), 401
            token = auth_header.split(" ", 1)[1]

            try:
                payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token has expired. Please log in again"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401
        
            g.user_id = payload.get("sub")
            g.role = payload.get("role")
            print(f"Authentiocated user: {g.user_id} with role: {g.role}")

            return f(*args, **kwargs)
        return decorated
    
    def recipe_to_dict(row):
        return {
            "id": row["id"],
            "title": row["title"],
            "ingredients": row["ingredients"],
            "instructions": row["instructions"],
            "is_public": bool(row["is_public"]),
        }
    
    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


    @app.get("/recipes")
    @token_required
    def list_recipes():
        rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])
    
    @app.get("/recipes/<int:recipe_id>")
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

    @app.post("/recipes")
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
    
    @app.patch("/recipes/<int:recipe_id>")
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
    
    @app.delete("/recipes/<int:recipe_id>")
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
    
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    return app
