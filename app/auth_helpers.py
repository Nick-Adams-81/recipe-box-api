
from flask import g, jsonify, request, current_app
import jwt
from functools import wraps

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "auth token required"}), 401
        token = auth_header.split(" ", 1)[1]

        try:
            JWT_SECRET = current_app.config["JWT_SECRET"]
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

def recipe_to_dict(row, user_id=None):
    ratings = row.ratings
    rating_count = len(ratings)
    average_rating = None
    my_rating = None

    if rating_count > 0:
        total = sum(r.rating for r in ratings)
        average_rating = total / rating_count

    if user_id is not None:
        for r in ratings:
            if r.owner_id == user_id:
                my_rating = r.rating
                break 


    return {
        "id": row.id,
        "title": row.title,
        "ingredients": row.ingredients,
        "instructions": row.instructions,
        "is_public": bool(row.is_public),
        "cook_time": row.cook_time,
        "owner_id": row.owner_id,
        "average_rating": average_rating,
        "rating_count": rating_count,
        "my_rating": my_rating
    }