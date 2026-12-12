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

def _normalize_email(value: str | None) -> str | None: 
    """ Strips whitespace/lowercases an entire email address. 

    Args:  
        value: Raw mail text, or None

    Returns: 
        Normalized email, or unchanged input if None. 
    """
    return value.strip().lower() if value else value 

class RegistrationForm(FlaskForm): 
    "Sign up for SEEKERS and EMPLOYERS"
    role = RadioField(
        "I am a...", 
        choice=[
            (models.User.ROLE_SEEKER, "Job seeker"), 
            (models.User.ROLE_EMPLOYER, "Employer"), 
        ], 
        default=models.User.ROLE_SEEKER, 
        validators=[validators.DataRequired()]

    )

    email = StringField(
        "Email", 
        filters=[_normalize_email], 
        validators=[
                validators.DataRequired(), 
                validators.Email(), 
                validators.Length(max=255), 
                    ], 
    )
    password = PasswordField(
        "Password", 
        validators=[validators.DataRequired(), validators.Length(8, 128)], 
    )

    date_of_birth = DateField(
        "Date of birth", validators=[validators.Optional()]
    )
    terms = BooleanField(
        "I confirm I am at least 14 years old, that the information entered is accurate, and that I agree to the Terms of Service and Privacy Policy.", 
        validators=[
            validators.DataRequired(message="You must accept terms to continue.")
        ]
    )
def validate_email(self,  field:StringField) -> None: 
    """Rejects enmails already registered.

    Args: 
        field: The email field. 

    Raises: 
        ValidationError: when an email is already registered. 
    """
    existing = db.session.scalar(db.select(models.User).where(models.User.email == field.data))
    if existing is not None: 
        raise validators.ValidationError(
            "An account with this email already exists."
        )
## forgot pw??

def validate(self, extra_validators=None) -> bool: 
    """Validates form, once user agrees to terms. 

    Age rules here, rather than validate_age_of_birth: 
    Optional() skips the method, for an empty field. 

    """
    valid = super().validate(extra_validators) 
    if (self.role.data != models.User.ROLE_SEEKER
        or self.date_of_birth.errors): 
        return valid 
    
    error = self._date_of_birth_error() 
    if error: 
        self.date_of_birth.errors =[*self.date_of_birth.errors, error]
        return False 
    return valid 



