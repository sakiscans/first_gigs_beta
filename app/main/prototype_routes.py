#wireframe, also fake data: DELETE later

from flask import render_template

from app.main import bp
from app.main.sample_data import SAMPLE_JOBS

@bp.route("/login")
def login(): 
    """
    Setup Prototype login page.
    """
    return render_template("login.html")

@bp.route("/register")
def register(): 
    """
    Setup prototype registration page. 
    """
    return render_template("register.html")