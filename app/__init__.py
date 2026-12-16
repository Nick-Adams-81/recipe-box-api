"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from flask import Flask, g
from pathlib import Path
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp
from app.extensions import db, migrate, cache, limiter

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
TEST_MIGRATIONS_DB = INSTANCE_DIR / "recipes_migrations_test.db"

class Config:
    DEBUG = False
    JWT_SECRET = "helloworld12345"
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60
    SLOW_SERVICE_BASE_URL = "http://127.0.0.1:5001"

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = str(INSTANCE_DIR / "recipes.db")

class TestingConfig(Config):
    DEBUG = False
    DATABASE = str(INSTANCE_DIR / "recipes_test.db")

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

    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{app.config['DATABASE']}"

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()
        return app

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    return app
