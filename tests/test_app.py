from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User



def test_seeker_req_dob(app):  # pass
    user = User(email="l@example.com", role=User.ROLE_SEEKER)
    user.set_password("psyduck123")
    db.session.add(user)
    with pytest.raises(IntegrityError):
        db.session.commit()  # should raise integrity error because seeker must have dob
    db.session.rollback()


def test_employer_no_need_dob(app):  # pass
    user = User(email="m@example.com", role=User.ROLE_EMPLOYER)
    user.set_password("mewtwo123")
    db.session.add(user)
    db.session.commit()
    assert user.age() is None


def test_age_calculator(app):  # pass
    user = User(
        email="c@example.com",
        role=User.ROLE_SEEKER,
        date_of_birth=date(2010, 6, 15),
    )
    assert user.age(on=date(2025, 6, 14)) == 14
    assert user.age(on=date(2025, 6, 15)) == 15
