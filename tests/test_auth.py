"""Testing for registartion/role functionality"""

import datetime

import flask
import pytest

from app import models
from app.extensions import db

PASSWORD = "merp-merp-borp"
LOGIN_ERROR = (
    b"Incorrect email or password."  # check.. make sure this is the right msg
)
SEEKER_EMAIL = "snorlax@gmail.com"
EMPLOYER_EMAIL = "mrboss@gmail.com"


# testing layers rn of age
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
    except ValueError:  # possible leap year
        birthday = today.replace(year=today.year - age, day=28)
    return birthday - datetime.timedelta(days=30)


def _register_data(**overrides: str | None) -> dict[str, str]:
    """Build valid registration from the data. None= to omit field"""

    data = {
        "role": "seeker",
        "email": "snorlax@gmail.com",
        "password": PASSWORD,
        "date_of_birth": _dob_for_age(16).isoformat(),
        "terms": "y",
    }
    data.update(overrides)
    unknown = overrides.keys() - data.keys()
    assert not unknown, f"Unkown form fields: {unknown}"
    return {key: value for key, value in data.items() if value is not None}


def _add_user(
    app: flask.Flask,
    email: str,
    role: str,
    dob: datetime.date | None = None,
    is_active: bool = True,
) -> None:
    """does exactly what it's called."""
    with app.app_context():
        user = models.User(
            email=email, role=role, date_of_birth=dob, is_active=is_active
        )
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.commit()


def _make_seeker(
    app: flask.Flask,
    email: str = SEEKER_EMAIL,
    is_active: bool = True,
) -> None:
    """Est a mock job seeker."""
    _add_user(app, email, "seeker", _dob_for_age(16), is_active)


def _make_employer(app: flask.Flask, email: str = EMPLOYER_EMAIL) -> None:
    """Mock employer"""
    _add_user(app, email, "employer")


def _find_user(email: str) -> models.User | None:
    """email search"""
    return db.session.scalar(db.select(models.User).filter_by(email=email))


def _user_count(app: flask.Flask) -> int:
    """Returns the amount of existing users."""
    with app.app_context():
        return db.session.scalar(
            db.select(db.func.count()).select_from(models.User)
        )


def _login(client, email, password=PASSWORD, next_url=None):
    """Posts login form + optional next target."""
    url = "/login" if next_url is None else f"/login?next={next_url}"
    return client.post(url, data={"email": email, "password": password})


def _assert_rejected(app: flask.Flask, response) -> None:
    """Confirms the form was shown again + no account was actually est."""
    assert response.status_code == 200
    assert _user_count(app) == 0


# testing for regisration


def test_seeker_registers_and_lands_on_jobs_pages(app, client):
    dob = _dob_for_age(15)
    data = _register_data(date_of_birth=dob.isoformat())

    response = client.post("/register", data=data)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/jobs")

    with app.app_context():
        user = _find_user("snorlax@gmail.com")
        assert user.role == "seeker"
        assert user.date_of_birth == dob


def test_14_is_accepted(app, client):
    data = _register_data(date_of_birth=_dob_for_age(14).isoformat())
    response = client.post("/register", data=data)

    assert response.status_code == 302
    assert _user_count(app) == 1


def test_13_year_old_seeker_is_not_let_in_da_club(app, client):
    data = _register_data(date_of_birth=_dob_for_age(13).isoformat())
    _assert_rejected(app, client.post("/register", data=data))


def test_seeker_must_provide_dob(app, client):
    data = _register_data(date_of_birth=None)
    _assert_rejected(app, client.post("/register", data=data))


def test_future_dob_is_rejected(app, client):
    future = datetime.date.today() + datetime.timedelta(days=365)
    data = _register_data(date_of_birth=future.isoformat())
    _assert_rejected(app, client.post("/register", data=data))


def test_employers_need_not_to_provide_bday(app, client):
    data = _register_data(
        role="employer", email="mrboss@gmail.com", date_of_birth=None
    )

    response = client.post("/register", data=data)
    assert response.status_code == 302
    with app.app_context():
        user = _find_user("mrboss@gmail.com")
        assert user.role == "employer"
        assert user.date_of_birth is None


@pytest.mark.parametrize("role", ["admin", "superuser"])
def test_cannot_register_with_unknown_or_admin_role(app, client, role):
    data = _register_data(role=role)
    _assert_rejected(app, client.post("/register", data=data))


def test_terms_must_be_accepted_to_cont(app, client):
    data = _register_data(terms=None)
    _assert_rejected(app, client.post("/register", data=data))


def test_terms_acceptance_is_recorded(app, client):
    client.post("/register", data=_register_data())
    with app.app_context():
        user = _find_user("snorlax@gmail.com")
        assert user.terms_accepted_at is not None
        assert user.terms_version == app.config["TERMS_VERSION"]


def test_deactivated_user_signed_out(app, client): 
    _make_seeker(app)
    _login(client, SEEKER_EMAIL)
    assert client.get("/mygigs").status_code == 200

    user = _find_user(SEEKER_EMAIL)
    user.is_active = False
    db.session.commit()

    assert client.get("/mygigs").status_code == 302 


def test_duplicate_emails_are_rejected(app, client):
    _make_seeker(app, email="snorlax@gmail.com")
    response = client.post(
        "/register", data=_register_data(email="SNORLAX@gmail.com")
    )
    assert response.status_code == 200
    assert _user_count(app) == 1


def test_email_is_stored_in_lowercase(app, client):
    client.post("/register", data=_register_data(email="SnorLax@gmail.COM"))
    with app.app_context():
        assert _find_user("snorlax@gmail.com") is not None


def test_password_requirement_length_is_met(app, client):
    data = _register_data(password="short")
    _assert_rejected(app, client.post("/register", data=data))


def test_password_stored_hash(app, client):
    client.post("/register", data=_register_data())
    with app.app_context():
        user = _find_user("snorlax@gmail.com")
        assert PASSWORD not in user.password_hash
        assert user.check_password(PASSWORD)


# LOGIN TESTING


def test_login_signs_seeker_in(app, client):
    _make_seeker(app)
    response = _login(client, SEEKER_EMAIL)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/jobs")
    assert client.get("/mygigs").status_code == 200


def test_wrong_password_and_unknown_email_are_identical(app, client):
    _make_seeker(app)
    wrong_password = _login(client, "seeker@example.com", "not-the-password")
    unknown_email = _login(client, "noone@example.com")
    for response in (wrong_password, unknown_email):
        assert response.status_code == 200
        assert LOGIN_ERROR in response.data


def test_inactive_account_isnt_gonna_log_in(app, client):
    _make_seeker(app, is_active=False)
    response = _login(client, "seeker@example.com")
    assert response.status_code == 200
    assert LOGIN_ERROR in response.data
    assert client.get("/mygigs").status_code == 302


def test_login_follows_safe_url(app, client):
    _make_seeker(app)

    response = _login(client, SEEKER_EMAIL, next_url="/profile")

    assert response.headers["Location"].endswith("/profile")


def test_signed_in_user_leaves_the_login_page(app, client):
    _make_seeker(app)
    _login(client, SEEKER_EMAIL)
    assert client.get("/login").status_code == 302


@pytest.mark.parametrize(
    "next_url", ["https://memento.mori/", "//memento.mori"]
)
def test_login_ignores_unsafe_url(app, client, next_url):
    _make_seeker(app)
    response = _login(client, SEEKER_EMAIL, next_url=next_url)

    assert response.status_code == 302
    assert "memento.mori" not in response.headers["Location"]


def test_signed_in_user_redirected_away_from_login(app, client):
    _make_seeker(app)
    _login(client, SEEKER_EMAIL)
    assert client.get("/login").status_code == 302


# LOGOUT TESTING


def test_logout_rejects_get_requests(app, client):
    _make_seeker(app)
    _login(client, SEEKER_EMAIL)

    assert client.get("/logout").status_code == 405
    assert client.get("/mygigs").status_code == 200


def test_logout_actually_signs_ppl_out(app, client):
    _make_seeker(app)
    _login(client, SEEKER_EMAIL)

    response = client.post("/logout")

    assert response.status_code == 302
    assert client.get("/mygigs").status_code == 302


# ROLE ACCESS
@pytest.mark.parametrize("path", ["/mygigs", "/profile"])
def test_logged_goes_to_login(client, path):
    response = client.get(path)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.parametrize("path", ["/mygigs", "/profile"])
def test_employer_gets_friendly_403_seeker_pages(app, client, path):
    _make_employer(app)
    _login(client, EMPLOYER_EMAIL)

    response = client.get(path)
    assert response.status_code == 403
    assert "text/html" in response.content_type
