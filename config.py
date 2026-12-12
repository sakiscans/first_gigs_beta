"""Configuration for each enviornment in the application."""

from datetime import timedelta
import os

from dotenv import load_dotenv

_BASEDIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(_BASEDIR, ".env"))


class Config:
    """Settings consistently shared by every enviornment."""

    MIN_SIGNUP_AGE = 14
    TERMS_VERSION = "2026-12-draft"
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024 
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + os.path.join(_BASEDIR, "firstgigs.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Local development with DEBUG on."""

    DEBUG = True


class TestingConfig(Config):
    """Automated testing: in-memory DB, CSRF works."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False  # Disable CSRF protection for testing


class ProductionConfig(Config):
    """Live site. SECRET_KEY comes from environemnt."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    SECRET_KEY = os.environ.get("SECRET_KEY")


config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
