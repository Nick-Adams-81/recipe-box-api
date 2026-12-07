from flask import Blueprint, request, current_app
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
from pathlib import Path
from app.db import get_db
from app.services.auth_service import register_user, login_user, get_current_user_from_token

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
    
    success, error_code = register_user(email, password)

    if not success and error_code == "email_exists":
        return {"error": "account with that email already exists"}, 409
    return {"email": email}, 201

@auth_bp.post("/login")
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "email and password are required"}, 400
    
    success, user_info, error_code = login_user(email, password)

    if not success and error_code == "invalid_credentials":
        return {"error": "Invalid credentials"}, 401
    return user_info, 200

@auth_bp.get("/me")
def get_me():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return {"error": "Missing or invalid authorization header"}, 401
    
    token = auth_header.split(" ", 1)[1].strip()
    success, user, error_code = get_current_user_from_token(token)

    if not success:
        return {"error": "Invalid credentials"}, 401
    return user, 200
