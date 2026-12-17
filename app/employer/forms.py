import decimal 
import re 
from flask import current_app 
from flask_wtf import FlaskForm 
from wtforms import fiends, validators

from app import categories, dates, models 
from app.extensions import db 

"""
module level constants for input validation 
\d : digit 
[\d\s().-]* : 0 or more digits, spaces, parenthesis, periods 
\d - ends with a digit 

ie
_ZIP_PATTERN matches US Zip codes INC 4 digit extensions 
re.compile() = reusable regular expression 
"""
_EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_LINK_PATTERN = re.compile(r"https?:|www\.", re.IGNORECASE)
_PHONE_RUN_PATTERN = re.compile(r"\d[\d\s().-]*\d")
_SHORT_PHONE_PATTERN = re.compile(r"\b\d{3}[\s.-]\d{4}\b")
_ZIP_PATTERN = re.compile(r"\d{5}(-\d{4})?")

_MAX_JOB_MIN_AGE = 99 #just using ridiculoysly high cap for this. 
_MAX_HOURLY_PAY = decimal.Decimal("10000") 

def _strip(value): 
    """remove whitespace from input"""
    return value.strip() if isinstance(value, str) else value 