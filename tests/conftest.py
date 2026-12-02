import pytest 
from app import create_app 
from app.extensions import db 

@pytest.fixture() 
def app(): 
    #fresh flask app with memory test database for each test
    app = create_app("testing")
    with app.app_context(): 
        db.create_all()
        yield app #test then will get access to app/db

        #test finishes, close db + move to tables estb. 
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app): 
    return app.test_client()
