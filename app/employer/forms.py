import decimal 
import re 
from flask import current_app 
from flask_wtf import FlaskForm 
from wtforms import fields, validators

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
    """Create/edit job listing. 
    Attr: 
        business: Business the job belongs to, used for duplicate checks 
        job: Job being edited, None when creating 
    """

    title = fields.StringField(
        "Job title",
        validators=[
            validators.InputRequired(), 
            validators.Length(min=3, max=120),
            _no_contact_info,
        ],
    )
    category = fields.SelectField(
        "Category",
        choices= _category_choices(), 
        validators=[validators.DataRequired("Please choose a category.")],

    )
    employment_type = fields.SelectField(
        "Job type",
        choices=[("", "Select a type")]
        + list(models.Job.EMPLOYMENT_LABELS.items()),
        validators=[validators.DataRequired("Please choose a job type.")],

    )

    description = fields.TextAreaField(
        "Description",
        filters=[_strip], 
        validators=[
            validators.InputRequired(), 
            validators.Length(min=20, max=3000),
            _no_contact_info,
        ],
    )

    responsibilities = fields.TextAreaField(
        "What you'll do", 
        filtesr=[_strip],
        validators=[
            validators.InputRequired(), 
            validators.Length(min=10, max=2000),
            _no_contact_info,
        ],

    ) 
    
    skills = fields.TextAreaField(
        "Skills or requirements (optional)", 
        filters =[_strip], 
        validators=[
            validators.Optional(), 
            validators.Length(max=1000),
            _no_contact_info,
        ],
    )

    min_age = fields.IntegerField(
        "Minimum age",
        validators=[validators.InputRequired("Enter a minimum age.")],

    )
    experience_required = fields.BooleanField("Experience required")
    schedule = fields.StringField(
        "Schedule", 
        filters=[_strip], 
        validators=[
            validators.InputRequired(), 
            validators.Length(min=3, max=200),
            _no_contact_info,
        ],
    )
    
    pay_min = fields.DecimalField(
        "Lowest hourly pay ($, optional)", validators=[validators.Optional()]

    )

    pay_max = fields.DecimalField(
        "Highest hourly pay ($, optional)", validators=[validators.Optional()]

    )

    deadline = fields.DateField(
        "Apply by (optional)", validator=[validators.Optional()]
    )

    def __init__(self, *args, business=None, job=None, **kwargs): 
        super().__init__(*args, **kwargs)
        self.business = business 
        self.job = job 
    
    def validate_title(self, field): 
        """Rejects duplicate named listings from the same business."""

        if self.business is None or not field.data: 
            return 
        
        query = (
            db.select(models.Job.id)
            .where(models.Job.business_id == self.business.id)
            .where(db.func.lower(models.Job.title) == field.data.lower())
            .where(models.Job.status != models.Job.STATUS_REMOVED)
        )

        if self.job is not None: 
            query = query.where(models.Job.id != self.job.id)
        if db.session.scalar(query) is not None: 
            raise validators.ValidationError(
                "You already have a job listing with this title."
            )
    
    def validate_min_age(self, field): 
        """Maintains the minimum age within the allowed range."""
        if field.data is None: 
            return 
        lowest = current_app.config["MIN_SIGNUP_AGE"]
        if field.data < lowest or field.data > _MAX_JOB_MIN_AGE: 
            raise validators.ValidationError(
                f"Minimum age must be between {lowest} and {_MAX_JOB_MIN_AGE}."

            )
        
    def _validate_pay(self, field): 
        value = field.data 
        if value is None: 
            return 
        if not value.is_finite(): 
            raise validators.ValidationError("Enter a valid dollar amount.")
        if value <= 0 or value > _MAX_HOURLY_PAY: 
            raise validators.ValidationError(
                f"Pay must be more than $0 and at most ${_MAX_HOURLY_PAY}."
            )
        
        if value.as_tuple().exponent < -2: 
            raise validators.ValidationError("use at most two decimal places.")
        

    def validate_pay_min(self, field): 
        """Checks lowest pay is an actual dollar amount."""
        self._validate_pay(field)
    
    def validate_pay_max(self, field): 
        """Ensures the highest pay is not below the lowest."""
        self._validate_pay(field)
        low = self.pay_min.data
        high = field.data 
        if ( 
            low is not None 
            and high is not None 
            and low.is_finite()
            and high.is_finite()
            and high < low
        ): 
            raise validators.ValidationError(
                "The highest pay cannot be less than the lowest pay."
            )
    
    def validate_deadline(self, field): 
        """Rejects a deadline that has since passed. """
        if field.data is not None and field.data < dates.today(): 
            raise validators.ValidationError("The deadline cannot be a past date.")