# app create
from flask import Flask 
from config import config
from app.extensions import db, migrate, login_manager, csrf

def create_app(config_name="development"): 
    """create/configure firtgigs flask app """
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # load config 
    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    login_manager.init_app(app)
    csrf.init_app(app)

    #importing models from sql academy 
    from app import models
    
    # register blueprint 
    from app.main import bp as main_bp 
    app.register_blueprint(main_bp)

    return app 