from flask import Flask
from flask_swagger_ui import get_swaggerui_blueprint


def create_app():
    from .logger import setup_logging

    setup_logging()

    app = Flask(__name__)
    app.config.from_object("app.config.Config")
    SWAGGER_URL = "/docs"
    API_URL = "/static/swagger.json"
    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL, API_URL, config={"app_name": "Flask Task API"}
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

    from .routes import main

    app.register_blueprint(main)

    from .errors import register_error_handlers

    register_error_handlers(app)

    from app.database.db import close_db

    app.teardown_appcontext(close_db)

    return app
