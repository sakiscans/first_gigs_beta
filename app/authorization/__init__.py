"""Authorization blueprint: registration, login, logout, role checking."""

from flask import Blueprint

bp = Blueprint("authorization", __name__)

from app.authorization import routes  # noqa: E402, F401
