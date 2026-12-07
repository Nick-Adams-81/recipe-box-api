"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from flask import Flask, g
import os
from dotenv import load_dotenv
from pathlib import Path
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp


class Config:
    DEBUG = False
    JWT_SECRET = "helloworld12345"

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"

class TestingConfig(Config):
    DEBUG = False
    DATABASE = "recipes_test.db"

class ProductionConfig(Config):
    pass


def create_app(config_name="development"):
    app = Flask(__name__)

    config_classes = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig
    }

    config_class = config_classes[config_name]
    app.config.from_object(config_class)


    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()
        return app

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    return app
