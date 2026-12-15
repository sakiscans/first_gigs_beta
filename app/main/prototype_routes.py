# wireframe, also fake data: DELETE later

from flask import render_template

from app import models
from app.authorization import decorators
from app.main import bp, sample_data


@bp.route("/jobs")
def jobs() -> str:
    """Setup prototype job board"""
    return render_template("jobs.html", jobs=sample_data.SAMPLE_JOBS)


@bp.route("/mygigs")
@decorators.role_required(models.User.ROLE_SEEKER)
def mygigs() -> str:
    """Setup prototype application status tracker."""
    return render_template("mygigs.html", jobs=sample_data.SAMPLE_JOBS[:2])


@bp.route("/profile")
@decorators.role_required(models.User.ROLE_SEEKER)
def profile() -> str:
    """Setup protype profile page."""
    return render_template("profile.html")
