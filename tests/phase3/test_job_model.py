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


class TestPay: 
    def test_pay_display(self, make_business, make_job): 
        business=make_business()
        job = make_job(business, pay_min_cents=1500, pay_max_cents=1800)
        assert job.pay_display == "$15.00-$18.00/hr"
    
    def test_single_play(self, make_business, make_job): 
        business = make_business()
        job = make_job(business, pay_min_cents=1650)
        assert job.pay_display == "$16.50/hr"
    
    def test_equal_pay_shows_once(self, make_business, make_job): 
        business = make_business()
        job = make_job(business, pay_min_cents=1500, pay_max_cents=1500)
        assert job.pay_display == "$15.00/hr"

    def test_no_pay(self, make_business, make_job): 
        business = make_business()
        assert make_job(business).pay_display == "Pay not listed"
    
    def test_only_max(self, make_business, make_job): 
        business = make_business() 
        job = make_job(business, pay_max_cents=2000)
        assert job.pay_display == "Up to $20.00/hr"

class TestLifecycle: 
    def test_publish_verified_goes_live(self, make_business, make_job): 
        job = make_job(make_business(verified=True), status="draft")
        job.publish(TODAY)
        assert job.status == "active"
        assert job.posted_at is not None 
    
    def test_publish_unverified_goes_review(self, make_business, make_job): 
        job = make_job(make_business(verified=False), status="draft")
        job.publish(TODAY)
        assert job.status == "pending_review"
        assert job.posted_at is None 
    
    def test_publish_refuses_past_deadline(self, make_business, make_job):
        job = make_job(
            make_business(), status="draft", deadline=TODAY - DAY
        )
        with pytest.raises(ValueError): 
            job.publish(TODAY)
        assert job.status == "draft"

    @pytest.mark.parametrize("status", ["active", "closed", "removed", "pending_review"])
    def test_cannot_publish_from_other_states(
        self, status, make_business, make_job
    ): 
        job = make_job(make_business(), status=status)
        with pytest.raises(ValueError): 
            job.publish(TODAY)
    