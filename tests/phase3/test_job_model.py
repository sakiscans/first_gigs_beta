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
    
    def test_bad_status_is_rejected(self, make_business, make_job): 
        business = make_business()
        _expect_db_rejects(lambda: make_job(business, status="bogus"))
    
    def test_bad_employment_type_is_rejected(self, make_business, make_job): 
        business = make_business()
        _expect_db_rejects(lambda: make_job(business, employment_type="bogus"))
    
    def test_bad_verification_statusgets_rejected(self, make_user): 

        owner = make_user()
        def make(): 
            db.session.add(
                models.Business(
                    owner_id=owner.id, 
                    name="X Co", 
                    category="Retail",
                    city="Los Angeles",
                    state="CA",
                    zip_code="90066",
                    verification_status="bogus",
                )
            )

    def test_one_business_per_owner(self, make_user, make_business): 
        owner = make_user()
        first = make_business(owner=owner)

        def make(): 
            db.session.add(
                models.Business(
                    owner_id = first.owner_id, 
                    name="Second",
                    category="Retail",
                    city="Los Angeles",
                    zip_code="90066",
                )
            )
        _expect_db_rejects(make)