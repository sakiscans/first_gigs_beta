"""TESTS employer area: accesss, pwnership, validation, lifecycle"""

import datetime 
import pytest

from app import models
from app.extensions import db 

DAY = datetime.timedelta(days=1)

BUSINESS_DATA = {
    "name": "Sunny Cafe", 
    "category": "Food service", 
    "city": "Los Angeles",
    "state": "CA",
    "zip_code": "90021", 
    "description": "Hip clothes.",
    "contact_email": "wawa@gmail.com", 
    "contact_phone": "", 
}

def _job_data(**overrides): 
    data = {
        "title": "Weekend Barista", 
        "category": "Food service",
        "employment_type": "part_time", 
        "description": "Make coffe and greet customers at the counter.",
        "responsibilities": "Take orders, make drinks, keep the counter clean.",
        "skills": "",
        "min_age": "16", 
        "schedule": "Weekends 10am-4pm",
        "pay_min": "15.00",
        "pay_max": "18.00",
        "deadline": "",
    }
    data.update(overrides)
    return data 

def _count(model): 
    return db.session.scalar(db.select(db.func.count()).select_from(model))

def _only_job(): 
    return db.session.scalar(db.select(models.Job))

@pytest.fixture 
def employer(make_user, make_business, login): 
    user = make_user()
    business = make_business(owner=user)
    login(user)
    return user, business 

class TestAccess: 
    def test_signed_out_redirects_to_login(self, client): 
        response = client.get("/employer/")
        assert response.status_code == 302 
        assert "/login" in response.headers["Location"]

    def test_seeker_gets_403_everywhere(self, client, make_user, login): 
        seeker = make_user(role=models.User.ROLE_SEEKER)
        login(seeker)
        for path in ["/employer/", "/employer/business", "/employer/jobs/new"]: 
            assert client.get(path).status_code == 403
        assert client.post("/employer/business", data=BUSINESS_DATA).status_code == 403

    def test_employer_login_lands_on_dashboard(self, client, make_user, login): 
        response = login(make_user())
        assert response.status_code == 302 
        assert response.headers["Location"].endswith("/employer/")

    def test_seeker_login_lands_on_job_board(self, client, make_user, login): 
        response = login(make_user(role=models.User.ROLE_SEEKER))
        assert response.headers["Location"].endswith("/jobs")

    def test_seeker_login_lands_on_job_board(self, client, make_user, login): 
        response = login(make_user(role=models.User.ROLE_SEEKER))
        assert response.headers["Location"].endswith("/jobs")


class TestBusiness:
    def test_dashboard_without_business_goes_to_setup(
        self, client, make_user, login
    ):
        login(make_user())
        response = client.get("/employer/")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/employer/business")

    def test_job_page_without_business_goes_to_setup(
        self, client, make_user, login
    ):
        login(make_user())
        response = client.get("/employer/jobs/new")
        assert response.headers["Location"].endswith("/employer/business")

    def test_create_business_starts_pending(self, client, make_user, login):
        user = make_user()
        login(user)
        response = client.post("/employer/business", data=BUSINESS_DATA)
        assert response.status_code == 302
        business = db.session.scalar(db.select(models.Business))
        assert business.owner_id == user.id
        assert business.verification_status == "pending"

    def test_cannot_self_approve_or_pick_owner(
        self, client, make_user, login
    ):
        user = make_user()
        other = make_user()
        login(user)
        data = dict(
            BUSINESS_DATA,
            verification_status="approved",
            owner_id=str(other.id),
        )
        client.post("/employer/business", data=data)
        business = db.session.scalar(db.select(models.Business))
        assert business.verification_status == "pending"
        assert business.owner_id == user.id

    def test_second_post_edits_instead_of_duplicating(
        self, client, make_user, login
    ):
        login(make_user())
        client.post("/employer/business", data=BUSINESS_DATA)
        client.post("/employer/business", data=dict(BUSINESS_DATA, name="Moon Cafe"))
        assert _count(models.Business) == 1
        assert db.session.scalar(db.select(models.Business)).name == "Moon Cafe"

    def test_renaming_verified_business_requires_review(self, client, employer):
        _, business = employer
        data = dict(BUSINESS_DATA, name="Totally Different Name")
        client.post("/employer/business", data=data)
        db.session.refresh(business)
        assert business.verification_status == "pending"

    def test_minor_edit_keeps_verification(self, client, employer):
        _, business = employer
        data = dict(
            BUSINESS_DATA,
            name=business.name,
            city=business.city,
            zip_code=business.zip_code,
            description="New description text.",
        )
        client.post("/employer/business", data=data)
        db.session.refresh(business)
        assert business.verification_status == "approved"
        assert business.description == "New description text."

    @pytest.mark.parametrize(
        "changes",
        [
            {"state": "ZZ"},
            {"zip_code": "ABCDE"},
            {"zip_code": "1234"},
            {"name": ""},
            {"contact_email": "not-an-email"},
            {"description": "Call us at 949-555-1234 today"},
            {"description": "Email me at boss@example.com"},
            {"description": "Visit www.example.com"},
        ],
    )
    def test_bad_business_input_is_rejected(
        self, changes, client, make_user, login
    ):
        login(make_user())
        response = client.post("/employer/business", data=dict(BUSINESS_DATA, **changes))
        assert response.status_code == 200
        assert _count(models.Business) == 0
