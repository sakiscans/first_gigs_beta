"""Testing for registartion/role functionality """
import datetime
import flask 
import pytest
from app import models 
from app.extensions import db

PASSWORD = "merp-merp-borp"
LOGIN_ERROR = b"Incorrect email or password." #check.. make sure this is the right msg 

#testing layers rn of age 
def _dob_for_age(age: int) -> datetime.date: 
    """Returns DOB for someone who is 'age'. 

    30-day cushion exists to prevent the testing from flipping on birthday / timezone edges.
    NOTE: Exact boundry testing is in test_age_groups.py 

    Args: 
        age: In whole years

    Returns: 
        DOB roughly 'age' years and 30 days prior to today. 
    """
    today = datetime.date.today()

    try: 
        birthday = today.replace(year=today.year - age)
    except ValueError: #possible leap year 
        birthday = today.replace(year=today.year - age, day=28)
    return birthday - datetime.timedelta(days=30)
