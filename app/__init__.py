"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
from flask import Flask, g, jsonify, request
import os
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

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    return app
