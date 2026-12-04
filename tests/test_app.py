from app import create_app 


def test_testing_configuration_gets_applied_appropriately(app):
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"

def test_development_configuration_will_enable_debugging(): 
    assert create_app("development").config["DEBUG"] is True 
