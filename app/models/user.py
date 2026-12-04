from datetime import UTC, date, datetime

from flask_login import UserMixin
from sqlalchemy import CheckConstraint
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('seeker', 'employer', 'admin')",
            name="ck_seeker_role",
        ),
        CheckConstraint(
            "role != 'seeker' OR date_of_birth IS NOT NULL",
            name="ck_seeker_has_dob",
        ) 
    )

    ROLE_SEEKER = "seeker"
    ROLE_EMPLOYER = "employer"
    ROLE_ADMIN = "admin"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    date_of_birth = db.Column(
        db.Date, nullable=True
    )  # we will enforce strict birthday lims alternatively, so employers wont crash.
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(UTC), nullable=False
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def age(self, on=None) -> int | None:
        """Computes the user's name in years.

        Args:
            on: Data which computes the age. Defaults to today.

        Returns:
            The user's age in years, or None if no DOB stored.
        """
        if self.date_of_birth is None:
            return None
        on = on or date.today()
        dob = self.date_of_birth
        return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


terms_accepted_at = db.Column(db.DateTime, nullable=True)
terms_version = db.Column(db.String(30), nullable=True)
deletion_requested_at = db.Column(db.DateTime, nullable=True)