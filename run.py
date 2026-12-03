import os

from app import create_app

# create flask app using create_app function from app/__init__.py
app = create_app(os.environ.get("FLASK_CONFIG", "development"))
