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

@bp.route("/jobs")
def jobs(): 
    """
    Setup prototype job board
    """
    return render_template("jobs.html", jobs=SAMPLE_JOBS)

@bp.route("/mygigs")
def mygigs(): 
    """
    Setup prototype application status tracker.
    """
    return render_template("mygigs.html", jobs=SAMPLE_JOBS[:2])

@bp.route("/profile")
def profile(): 
    """
    Setup protype profile page.
    """
    return render_template("profile.html")