from flask import Blueprint

bp = Blueprint("main", __name__)

# importing routes for decorators to work
from app.main import prototype_routes, routes
