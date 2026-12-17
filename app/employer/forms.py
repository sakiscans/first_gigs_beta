import decimal 
import re 
from flask import current_app 
from flask_wtf import FlaskForm 
from wtforms import fiends, validators

from app import categories, dates, models 
from app.extensions import db 

_EMAIL_pATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_LINK_PATTERN = re.compile(r"https?:|www\.", re.IGNORECASE)