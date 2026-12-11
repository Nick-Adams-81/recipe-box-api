from app.extensions import db
from app.auth_helpers import recipe_to_dict
from app.models import Recipe, Rating
from sqlalchemy.exc import IntegrityError

def get_all_recipes():
    # db = get_db()
    # rows = db.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    # return [recipe_to_dict(r) for r in rows]
    recipes = Recipe.query.order_by(Recipe.id).all()
    return [recipe_to_dict(r) for r in recipes]

def get_recipe_by_id(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    return recipe

def create_recipe_for_user(user_id, data):
    # db = get_db()
    # try:
    #     cur = db.execute(
    #         "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
    #         " VALUES (?, ?, ?, ?, ?)",
    #         (
    #             data["title"],
    #             data["ingredients"],
    #             data.get("instructions", ""),
    #             1 if data.get("is_public", True) else 0,
    #             user_id
    #         ),
    #     )
    #     db.commit()
    # except sqlite3.IntegrityError:
    #     return None
    # row = db.execute(
    #     "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    # ).fetchone()
    # return row
    recipe = Recipe(
        title = data["title"],
        ingredients = data["ingredients"],
        instructions = data.get("instructions", ""),
        is_public = 1 if data.get("is_public", True) else 0,
    )
    recipe.owner_id = user_id
    try:
        db.session.add(recipe)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None
    return recipe

def update_recipe_for_user(user_id, recipe_id, data):
    recipe = Recipe.query.filter_by(id=recipe_id, owner_id=user_id).first()
    if not recipe:
        return None
    
    if "title" in data:
        recipe.title = data["title"]
    if "ingredients" in data:
        recipe.ingredients = data["ingredients"]
    if "instructions" in data:
        recipe.instructions = data["instructions"]
    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0

    db.session.commit()
    return recipe

def delete_recipe_for_user(user_id, recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id, owner_id=user_id).first()
    if not recipe:
        return None
    db.session.delete(recipe)
    db.session.commit()
    return True

def set_recipe_rating(user_id, recipe_id, rating, comments=None):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        raise ValueError("Recipe not found")
    rating_row = Rating.query.filter_by(
        recipe_id=recipe_id,
        owner_id=user_id
    ).first()

    if rating_row is None:
        rating_row = Rating(
            recipe_id=recipe_id,
            owner_id=user_id
        )

    rating_row.rating = rating
    rating_row.comments = comments

    db.session.add(rating_row)
    db.session.commit()

    return recipe