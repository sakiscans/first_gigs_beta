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

def _category_choices(): 
    return [("", "Select a category")] + [(c, c) for c in categories.CATEGORIES] 

def _contains_contact_info(text: str) -> bool: 
    """True if text holds phone/email/link"""
    if _EMAIL_PATTERN.search(text) or _LINK_PATTERN.search(text): 
        return True 
    if _SHORT_PHONE_PATTERN.search(text): 
        return True 
    for run in _PHONE_RUN_PATTERN.findall(text): 
        if sum(ch.isdigit() for ch in run) >= 10: 
            return True 
    return False 

def _no_contact_info(form, field): 
    """Rejects phone numbers, emails, links in public texts
    
    listings are public + going to be read by minors so keeping contact details out 
    keeps conversations on firstgigs! .. a filter, but not a guarantee, so moderation + reporting needs to be strong stil 
    
    Raises: 
        ValidationError: If the text looks like it has contact details."""
    if field.data and _contains_contact_info(field.data): 
        raise validators.ValidationError(
            "Please don't include phone numbers, emails, or links. " 
            "Applicants will contact you through FirstGigs."
        ) 


class BusinessForm(FlaskForm):
    """Create/edit employer's business prof. 
    verification can only be changed by admin. """
    
    name = fields.StringField(
        "Business name",
        filters=[_strip], 
        validators=[
            validators.InputRequired(),
            validators.Length(min=2, max=120), 
            _no_contact_info,

        ],

    )
    category = fields.SelectField(
        "Category", 
        choices=_category_choices(), 
        validators=[validators.DataRequired("Please choose a category.")], 
    ) 

    city = fields.StringField( 
        "City", 
        filters=[_strip],
        validators=[
            validators.InputRequired(), 
            validators.Length(min=2, max=80), 
            _no_contact_info,
        ],
    )

    state = fields.SelectField(
        "State", 
        choices=[("", "Select")] + [(s, s) for s in categories.US_STATE_CODES], 
        validators=[validators.DataRequired("Please choose a state.")],
    )

    zip_code = fields.StringField(
        "ZIP code", 
        filters=[_strip], 
        validators=[
            validators.InputRequired(), 
            validators.Regexp(
                _ZIP_PATTERN.pattern + "$", 
                message="Enter a 5-digit ZIP code.",
            ),
        ],
    )

    description = fields.TextAreaField(
        "About your business", 
        filters=[_strip], 
        validators=[
            validators.Optional(), 
            validators.Length(max=1000), 
            _no_contact_info, 
        ],
    )

    contact_email = fields.StringField(
        "Private contact email",
        filters=[_strip],  
        validators=[
            validators.InputRequired(), 
            validators.Email(),
            validators.Length(max=255),
        ],
    )

    contact_phone = fields.StringField(
        "Private contact phone (optional)",
        filters=[_strip], 
        validators=[validators.Optional(), validators.Length(max=30)],
    )


class JobForm(FlaskForm): 
    """Create/edit job listing. """