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
    
    def test_pause_then_republish_posted_at(
            self, make_business, make_job
    ): 
        job = make_job(make_business())
        first_posted = job.posted_at
        job.pause()
        assert job.status == "paused"
        job.publish(TODAY)
        assert job.status == "active"
        assert job.posted_at == first_posted
    
    def test_pause_only_live(self, make_business, make_job): 
        job = make_job(make_business(), status="draft")
        with pytest.raises(ValueError): 
            job.pause()
        
    
    def test_close(self, make_business, make_job):
        job = make_job(make_business())
        job.close()
        assert job.status == "closed"
        with pytest.raises(ValueError): 
            job.close()
    
    def test_late_live_job_display_expired(self, make_business, make_job): 
        job = make_job(make_business(), deadline=TODAY - DAY)
        assert job.display_status(TODAY) == "expired"
        assert job.status_label(TODAY) == "Expired"

    def test_delete_rules(self, make_business, make_job): 
        business = make_business()
        assert make_job(business, status="draft").can_delete 
        assert make_job(business, status="pending_review").can_delete
        assert not make_job(business, status="active").can_delete
        assert not make_job(business, status="removed").can_delete


class TestOpenSelect: 
    def _open_ids(self): 
        rows = db.session.scalars(models.Job.open_select(TODAY)).all()
        return {job.id for job in rows}
    
    def test_live_job_is_open(self, make_business, make_job): 
        job = make_job(make_business())
        assert job.id in self._open_ids()
        assert job.is_open(TODAY)
    
    @pytest.mark.parametrize(
        "status", 
        ["draft", "pending_review", "paused", "closed", "expired", "removed"],
    )
    def test_other_hidden_status(self, status, make_business, make_job): 
        job = make_job(make_business(), status=status)
        assert job.id not in self._open_ids()
        assert not job.is_open(TODAY)
    
    def test_deadline_today_open_yesterday_is_not(
            self, make_business, make_job
    ): 
        business = make_business()
        today_job = make_job(business, deadline=TODAY)
        late_job = make_job(business, deadline=TODAY - DAY)
        ids = self._open_ids()

        assert today_job.id in ids
        assert late_job.id not in ids 
        assert not late_job.is_open(TODAY)

    def test_unverified_business_hidden(self, make_business, make_job): 
        job = make_job(make_business(verified=False))
        assert job.id not in self._open_ids()
        assert not job.is_open(TODAY)

    def test_suspened_owner_gets_hidden(self, make_user, make_business, make_job): 
        owner = make_user()
        job = make_job(make_business(owner=owner))
        owner.is_active = False
        db.session.commit()
        assert job.id not in self._open_ids()
        assert not job.is_open(TODAY)




