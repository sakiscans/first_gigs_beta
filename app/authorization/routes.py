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

def _home_for(user: models.User) -> str: 
    """Returns the landing URL for logged in user. 

    Args: 
        user: Who just logged in.
    
    Returns: 
        URL that gets sent to them 
    """
    if user.role == models.User.ROLE_SEEKER: 
        return url_for("main.jobs")
    return url_for("main.index")

@bp.route("/register", methods=["GET", "POST"])
def register() -> str | Response: 
    """Display/processes sign up form

    NOTE: Seekers require a DOB. Employers do not have a stored DOB. 
    """
    if current_user.is_authenticated: 
        return redirect(_home_for(current_user))
    form = forms.RegistrationForm()
    if form.validate_on_submit(): 
        user = models.User(email=form.email.data, role=form.role.data)
        if user.role == models.User.ROLE_SEEKER: 
            user.date_of_birth = form.date_of_birth.data
        user.set_password(form.password.data)
        user.terms_accepted_at = datetime.now(UTC)
        user.terms_version = current_app.config["TERMS_VERSION"]

        db.session.add(user) 
        db.session.commit() 
        login_user(user)
        flash("Welcome to FirstGigs!", "success")
        return redirect(_home_for(user))
    
    #if form.errors: 
        #print("REGISTER ERRORS:", form.errors)
    return render_template("auth/register.html", form=form)



@bp.route("/login", methods=["GET","POST"])
def login() -> str | Response: 
    """Shows/processes login procedure"""
    if current_user.is_authenticated: 
        return redirect(_home_for(current_user))
    form = forms.LoginForm() 
    if form.validate_on_submit(): 
        user = db.session.scalar(
            db.select(models.User).where(models.User.email == form.email.data)
        )
        if (
            user is None 
            or not user.is_active 
            or not user.check_password(form.password.data)
        ): 
            flash("Incorrect email or password.", "error")
        else: 
            login_user(user)
            next_url = request.args.get("next")
            if _is_safe_next(next_url): 
                return redirect(next_url)
            return redirect(_home_for(user))
    return render_template("auth/login.html", form=form)




@bp.route("/logout", methods=["POST"])
@login_required
def logout() -> Response: 
    """Signs user out. Post only. Stray links/images do not have this power.

    Returns: 
        Redirect to home screen. 
    """
    logout_user() 
    flash("You have been signed out.", "success")
    return redirect(url_for("main.index"))