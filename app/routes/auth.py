from flask import Blueprint, request, current_app
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
from pathlib import Path
from app.db import get_db

auth_bp = Blueprint("auth", __name__)

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

@auth_bp.post("/register")
def register():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "email and password are required"}, 400

    db = get_db()
    password_hash = generate_password_hash(password)
    try:
        db.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, password_hash)
        )
        db.commit()
    except sqlite3.IntegrityError:
        return {"error": "account with that email already exists"}, 409

    return {"email": email}, 201
    
@auth_bp.post("/login")
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "email and password are required"}, 400
        
    db = get_db()

    user = db.execute(
        "SELECT id, email, password_hash, role FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if user is None:
        return {"error": "Invalid credentials"}, 401
    if not check_password_hash(user["password_hash"], password):
        return {"error": "Invalid credentials"}, 401
        
    user_id = user["id"]

    payload = {
        "sub": str(user_id),
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }

    JWT_SECRET = current_app.config["JWT_SECRET"]
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return {
        "id": user_id,
        "email": user["email"],
        "token": token
    }, 200
