from datetime import date
import pytest 
from sqlalchemy.exc import IntegrityError 

from app.extensions import db 
from app.models import User 


def test_home_page(client): 
    response = client.get("/")
    assert response.status_code == 200 
    assert b"FirstGigs" in response.data