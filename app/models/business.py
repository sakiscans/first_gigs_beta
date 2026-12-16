"""Business profile model."""

from datetime import UTC, datetime 
from app.extensions import db 

class Business(db.Model): 
    """Represents an employer's business profile. 
    Public pages can show name/categor/desc/location(city, state)
    Contact remains private 

    """
    __tablename__ = "businesses"
    __table_args__ = (
        db.CheckConstraint(
            "verification_status IN ('pending', 'approved', 'rejected')",
            name="ck_business_verfication_status",

        ),
        
        db.UniqueConstraint("owner_id", name="uq_businesses_owner_id"),
    )

    VERIFICATION_PENDING = "pending"
    VERIFICATION_APPROVED = "approved"
    VERIFICATION_REJECTED = "rejected"

    