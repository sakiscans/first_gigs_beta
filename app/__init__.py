"""Firstgigs application skeleton"""

from flask import Flask

from app import errors
from app.extensions import csrf, db, login_manager, migrate
from config import config


def create_app(config_name="development"):
    """Create/configures the firtgigs flask app

    Args:
        config_name: Key (config.config)

    Returns:
        configured flask app.

    Raises:
        RuntimeError: If production starts w/o SECRET_KEY

    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    if config_name == "production" and not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY  must be set in production.")

    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    login_manager.init_app(app)
    login_manager.login_view = "authorization.login"
    login_manager.login_message = "Log in to continue"
    login_manager.session_protection = "strong"
    csrf.init_app(app)

    # importing models from sql academy
    from app import models  # noqa: F401
    from app.authorization import bp as authorization_bp
    from app.main import bp as main_bp
    from app.employer import bp as employer_bp

    app.register_blueprint(authorization_bp)
    app.register_blueprint(employer_bp)
    app.register_blueprint(main_bp)
    errors.register_error_handlers(app)

    return app
