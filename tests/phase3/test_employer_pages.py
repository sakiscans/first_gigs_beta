"""TESTS employer area: accesss, pwnership, validation, lifecycle"""

import datetime 
import pytest

from app import models
from app.extensions import db 

DAY = datetime.timedelta(days=1)

BUSINESS_DATA = {
    "name": "Wawa's Corner", 
    "category": "Retail", 
    "city": "Ponyville",
    "state": "Equestria",
    "zip_code": "12662", 
    "description": "Hip clothes.",
    "contact_email": "wawa@gmail.com", 
    "contact_phone": "", 
}

def _job_data(**overrides): 
    data = {
        "title": "Greeter", 
        "category": "Retail",
        "employment_type": "part_time", 
        "description": "Say hi to everyone",
        "responsibilities": "saying hi nicely",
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
    return db.session.scalar(db.select(db.func.count().select_from(model)))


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
