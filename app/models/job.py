"""Job listing models"""

import decimal 
from datetime import UTC, date, datetime 
from sqlalchemy import Select 

from app.extensions import db
from app.models.business import Business 
from app.models.user import User


class Job(db.Model): 
    """job listing posted by business"""
    __tablename__ = "jobs"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('draft', 'pending_review', 'active', 'paused, " 
            "'closed', 'expired', 'removed')", 
            name="ck_job_status",
        ),

        db.CheckConstraint(
            "employment_type IN "
            "('part_time', 'full_time', 'seasonal', 'one_time')",
            name="ck_job_employment_type",

        ), 
        db.CheckConstraint("min_age >= 14", name="ck_job_min_age"),
    )
    
    STATUS_DRAFT = "draft"
    STATUS_PENDING_REVIEW = "pending_review"
    STATUS_ACTIVE = "active"
    STATUS_PAUSED = "paused"
    STATUS_CLOSED = "closed"
    STATUS_EXPIRED = "expired"
    STATUS_REMOVED = "removed"

    STATUS_LABELS = {
        STATUS_DRAFT: "Draft", 
        STATUS_PENDING_REVIEW: "Awaiting review", 
        STATUS_ACTIVE: "Live", 
        STATUS_PAUSED: "Paused", 
        STATUS_CLOSED: "Closed", 
        STATUS_EXPIRED: "Expired", 
        STATUS_REMOVED: "Removed",
        }

    EMPLOYMENT_PART_TIME = "part_time"
    EMPLOYMENT_FULL_TIME = "full_time"
    EMPLOYMENT_SEASONAL = "seasonal"
    EMPLOYMENT_ONE_TIME = "one_time"

    EMPLOYMENT_LABELS = {
        EMPLOYMENT_PART_TIME: "Part-time",
        EMPLOYMENT_FULL_TIME: "Full-time",
        EMPLOYMENT_SEASONAL: "Seasonal",
        EMPLOYMENT_ONE_TIME: "One-time gig",
        }

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer, db.ForeignKey("businesses.id"), nullable=False, index=True
        )

    title = db.Column(db.String(120), nullable=False)
    description =  (db.Column(db.Text, nullable=False))
    responsibilites = db.Column(db.Text, nullable=False)
    skills = db.Column(db.Text)
    min_age = db.Column(db.Integer, nullable=False)
    pay_min_cents = db.Column(db.Integer)
    pay_max_cents = db.Column(db.Integer)
    schedule = db.Column(db.String(200), nullable=False)
    employment_type = db.Column(db.String(20), nullable=False)
    experience_required = db.Column(db.Boolean, nullable=False)
    category = db.Column(db.String(60), nullable=False)
    deadline = db.COlumn(db.Date)
    status = db.Column(
        db.String(20), nullable=False, default=STATUS_DRAFT, index=True
    )
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(UTC)
        )
    
    updated_at = db.Column(
        db.DateTime, 
        nullable=False, 
        default=lambda: datetime.now(UTC), 
        onupdate=lambda: datetime.now(UTC),
    )
    
    posted_add = db.Column(db.DateTime)

    business = db.relationship(
        "Business", backref=db.backref("jobs", lazy="dynamic")
    )

    @classmethod 
    def open_select(cls, on:date) -> Select: 
        """Building query for jobs that seekers have authorization to see 
        If a job: 
            is live, 
            its deadine has not passed, 
            its business has been approved, 
            business owner's account is active, 
        
        then it is visible 
        """
        return (
            db.select(cls)
            .join(Business, cls.business_id == Business.id)
            .join(User, Business.owner_id == User.id)
            .where(cls.status == cls.STATUS_ACTIVE)
            .where (
                Business.verifiaction_status == Business.VERIFICATION_APPROVED
            )
            .where(User.is_active.is_(True))
            .where(db.or_(cls.deadline.is_(None), cls.deadline >= on))
        ) 
    def is_open(self, on: date) -> bool: 
        """True if seekers can view + apply to the job """
        if self.status != self.STATUS_ACTIVE: 
            return False 
        if self.deadline is not None and self.deadline < on: 
            return False 
        return self.business.is_verified and self.business.owner.is_active 
    
    def display_status(self, on:date) -> str: 
        """return status to show. late live jobs are expired"""
        if ( 
            self.status == self.STATUS_ACTIVE
            and self.deadline is not None 
            and self.deadline < on
        ): 
            return self.STATUS_EXPIRED
        return self.status 
    
    def status_label(self, on: date) -> str: 
        """returns status text, ie 'live' """
        return self.STATUS_LABELS[self.displaly_status(on)]
    
    @property 
    def employment_label(self) -> str: 
        """return employment type"""
        return self.EMPLOYMENT_LABELS[self.employment_type]
    
    @staticmethod 
    def _dollars(cents: int | None) -> decimal.Decimal | None:
        if cents is None: 
            return None 
        return decimal.Decimal(cents) / 100 
    
    @property 
    def pay_min(self) -> decimal.Decimal | None: 
        """return lowest hourly pay in $$, or none"""
        return self._dollars(self.pay_min_cents)
    
    @property 
    def pay_max(self) -> decimal.Decimal | None: 
        """same thing as above lol. """
        return self._dollars(self.pay_max_cents)


