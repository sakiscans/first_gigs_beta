"""Registration/login/logout routes."""
from datetime import UTC, datetime 
from urllib.parse import urlsplit
from flask import (
    render_template,
    current_app, 
    flash, 
    redirect, 
    request, 
    url_for, 
)

from flask_login import current_user, login_required, login_user, logout_user 
from werkzeug.wrappers import Response 
from app import models 
from app.authorization import bp, forms
from app.extensions import db


def _is_safe_next(target: str | None) -> bool: 
    """Verifies that a redirect target is a valid path. 
    Args: 
        target: 'next' URL from query
    
        Returns:   
            True, for same site paths (which blocks open redirects)
    """
    if not target or "\\" in target or not target.startswith("/"): 
        return False 
    parts = urlsplit(target)
    return not parts.scheme and not parts.netloc

#@bp.route("/")


#def index():
   # """Home page render"""
  #  return render_template("index.html", jobs=SAMPLE_JOBS[:2])
