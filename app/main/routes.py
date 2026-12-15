from flask import render_template

from app.main import bp
from app.main.sample_data import SAMPLE_JOBS


@bp.route("/")
def index():
    """Home page render"""
    return render_template("index.html", jobs=SAMPLE_JOBS[:2])
