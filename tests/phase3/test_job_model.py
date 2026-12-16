"""Test business + job models"""

import datetime 
import pytest 
from sqlalchemy import exc
from app import models
from app.extensions import db 

TODAY = datetime.date.today() 
DAY = datetime.timedelta(days=1)

def _expect_db_rejects(make_object): 
    with pytest.raises(exc.IntegrityError): 
        make_object()
        db.session.commit()
    db.session.rollback()

class TestConstraints:
    def test_min_age_below_14_gets_rejected(self, make_business, make_job): 
        business = make_business()
        _expect_db_rejects(lambda: make_job(business, min_age=13))
        