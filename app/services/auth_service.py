from typing import Tuple, Dict, Optional
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import get_db
from datetime import datetime, timedelta, timezone
import jwt
from flask import current_app

def register_user(email: str, password: str) -> Tuple[bool, Optional[str]]:

    """
    TODO: Implement registration of a new user
    Returns: 
        (True, None) on success
        (False, 'email_exists') if the email is taken
    """
    db = get_db()
    password_hash = generate_password_hash(password)
    try:
        db.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, password_hash)
        )
        db.commit()
    except sqlite3.IntegrityError:
        return False, "email_exists"

    return True, None

def login_user(email: str, password: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
    """
    Returns: 
        (True, user_info_dict, None) on success
        (False, None, "invalid_credentials") on bad email/password
    """
    db = get_db()

    user = db.execute(
        "SELECT id, email, password_hash, role FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if user is None:
        return False, None, "invalid_credentials"

    if not check_password_hash(user["password_hash"], password):
        return False, None, "invalid_credentials"

    user_id = user["id"]

    payload = {
        "sub": str(user_id),
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }

    JWT_SECRET = current_app.config["JWT_SECRET"]
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    user_info = {
        "id": user_id,
        "email": user["email"],
        "token": token,
    }

    return True, user_info, None


def get_current_user_from_token(token: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
    """
    Returns:
      (True, user_dict, None) on success
      (False, None, "invalid_token") if token is bad or expired
      (False, None, "user_not_found") if the user no longer exists
    """
    JWT_SECRET = current_app.config["JWT_SECRET"]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return False, None, "invalid_token"
    
    user_id = payload.get("sub")
    if user_id is None:
        return False, None, "invalid_token"
    
    db = get_db()
    user = db.execute(
        "SELECT id, email, role FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if user is None:
        return False, None, "user_not_found"
    
    user_dict = {
        "id": user["id"],
        "email": user["email"],
        "role": user["role"]
    }
    return True, user_dict, None