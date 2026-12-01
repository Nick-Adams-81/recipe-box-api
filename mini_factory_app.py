from flask import Flask, jsonify

class Config:
    DEBUG = False

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    pass

class TestingConfig(Config):
    DEBUG = False

def create_app(config_name="development"):
    app = Flask(__name__)
    
    config_classes = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig
    }

    config_class = config_classes[config_name]
    app.config.from_object(config_class)

    @app.get("/ping")
    def ping():
        return jsonify({"status": "ok"}), 200
    return app

if __name__ == "__main__":
    dev_app = create_app("development")
    print("dev debug:", dev_app.config["DEBUG"])

    prod_app = create_app("production")
    print("prod debug:", prod_app.config["DEBUG"])  
    # app = create_app("development")
    # app.run()