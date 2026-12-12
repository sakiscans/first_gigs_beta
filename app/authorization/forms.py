"""Forms for registration and login."""
from datetime import date 
from flask import current_app 
from flask_wtf import FlaskForm 
from wtforms import (
    BooleanField, 
    DateField, 
    PasswordField, 
    RadioField, 
    StringField, 
    validators 



)

from app import age_groups, models 
from app.extensions import db