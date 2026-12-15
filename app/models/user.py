"""User account basic model"""

from datetime import UTC, date, datetime

from flask_login import UserMixin
from sqlalchemy import CheckConstraint
from werkzeug.security import check_password_hash, generate_password_hash

from app import age_groups
from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    """Account options on FirstGigs: job seeker, employer, admin.

    Attributes:
        email: Unique, lowercase login
        role: ROLE_SEEKER (job seeker), ROLE_EMPLOYER (employer), ROLE_ADMIN (admin).
        date_of_birth: Required for seekers only.
        terms_accepted_at: The time when a user accepts the terms of service.
        deletion_requested_at: The time a user requests to delete their account.
    """

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('seeker', 'employer', 'admin')",
            name="ck_user_role",
        ),
        CheckConstraint(
            "role != 'seeker' OR date_of_birth IS NOT NULL",
            name="ck_seeker_has_dob",
        ),
    )

    ROLE_SEEKER = "seeker"
    ROLE_EMPLOYER = "employer"
    ROLE_ADMIN = "admin"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(UTC), nullable=False
    )

    terms_accepted_at = db.Column(db.DateTime, nullable=True)
    terms_version = db.Column(db.String(30), nullable=True)
    deletion_requested_at = db.Column(db.DateTime, nullable=True)

    def set_password(self, password) -> None:
        """Hashes + stores password.

        Args:
            password: plain-text. Never stored.
        """
        self.password_hash = generate_password_hash(password)

    def check_password(self, password) -> bool:
        """Checks password against stored hash.

        Args:
            password: plain-text password to check.

        Returns:
            True = If the password matches the hash.
        """
        return check_password_hash(self.password_hash, password)

    def age(self, on: date | None = None) -> int | None:
        """Computes This user's age in whole years.

        Args: on: Current date.

        Returns:
            Age in years, or None if DOB N/A.
        """
        if self.date_of_birth is None:
            return None
        return age_groups.calculate_age(self.date_of_birth, on or date.today())

    def age_group(self, on: date | None = None) -> age_groups.AgeGroup | None:
        """Organizes the user into corresponding age group.

        Args:
            on: Current date

        Returns:
            user's appropriate AgeGroup, None if under 14 or DOB not provided.
        """
        age = self.age(on)
        if age is None:
            return None
        return age_groups.age_group_for(age)


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    """Loads a user for Flask-Login.

    Args:
        user_id: User's ID. String from session.

    Returns:
        Corresponding user if exists, None, alternatively.
    """
    user = db.session.get(User, int(user_id))
    if user is None or not user.is_active: 
        return None 
    return user 
