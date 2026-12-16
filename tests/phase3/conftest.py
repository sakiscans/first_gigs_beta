"""P3 fixtures,, using db.sesion from test app context"""


import datetime 
import pytest
from app import models 
from app.extensions import db

PASSWORD = "breh123456"

def _birthday_for_age(age: int) -> datetime.date: 
    today = datetime.date.today()
    try: 
        return today.replace(year=today.year - age)
    except ValueError: 
        return today.replace(year=today.year - age, day=28)
    


@pytest.fixture 
def make_user(app): 
    """return function which creates saved user."""

    counter = {"n": 0}
    def make(role=models.User.ROLE_EMPLOYER, age=16, active=True): 
        counter["n"] += 1
        user = models.User(
            email=f"{role}{counter['n']}@example.com",
            role=role, 
            is_active=active,
        )

        if role == models.User.ROLE_SEEKER: 
            user.date_of_birth = _birthday_for_age(age)
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.commit()
        return user
    
    return make 

@pytest.fixture 
def make_business(make_user): 
    """Returns function which creates saved business + owner"""

    def make(owner=None, verified=True, name="Dingo Cafe"): 
        owner = owner or make_user() 
        business= models.Business(
            owner_id = owner.id, 
            name=name, 
            category="Food service",
            city="Los angeles", 
            state="CA",
            zip_code="90066",
            description="Dingo's bingsoo cafe", 
            contact_email="private-owner@example.com",
            contact_phone="310-222-3621",
            verification_status=( 
                models.Business.VERIFICATION_APPROVED
                if verified 
                else models.Business.VERIFICATION_PENDING
            ), 
        )

        db.session.add(business)
        db.session.commit()
        return business 
    return make

@pytest.fixture
def make_job(): 
    """return function creating saved job for business"""
    counter = {"n": 0}

    def make(business, **overrides): 
        counter["n"] += 1 
        values = dict(
            business_id=business.id,
            title=f"Barista {counter['n']}", 
            description="Make mango bingsoo and greet customers!",
            responsibilites="Take orders, make bingsooo, drinks, and keep the area clean.",
            min_age=16, 
            schedule="Weekends 10am-4pm", 
            employment_type=models.Job.EMPLOYMENT_PART_TIME,
            experience_required=False, 
            category="Food service",
            status=models.Job.STATUS_ACTIVE,
        )
        values.update(overrides)

        if ( 
            values["status"] == models.Job.STATUS_ACTIVE 
            and "posted-at" not in values 
        ): 
            values["posted_at"]= datetime.datetime.now(datetime.UTC)
        
        job = models.Job(**values)
        db.session.add(job)
        db.session.commit()
        return job 
    return make 

@pytest.fixture 
def login(client): 
    """return function to sign user in"""
    def do_login(user): 
        return client.post(
            "/login", data={"email": user.email, "password": PASSWORD}
        )
    return do_login