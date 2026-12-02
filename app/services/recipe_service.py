from app.db import get_db
from app.auth_helpers import recipe_to_dict
import sqlite3

def get_all_recipes():
    db = get_db()
    rows = db.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return [recipe_to_dict(r) for r in rows]

def get_recipe_by_id(id):
    db = get_db()
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (id,)
    ).fetchone()
    return row

def create_recipe_for_user(user_id, data):
    db = get_db()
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
        return None
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return row