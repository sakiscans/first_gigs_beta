from flask import render_template

from app.main import bp


@bp.route("/")
def index():
    """Home page route"""
    return render_template("index.html")
