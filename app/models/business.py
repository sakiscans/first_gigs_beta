"""Business profile model."""

from datetime import UTC, datetime 
from app.extensions import db 

class Business(db.Model): 
    """Represents an employer's business profile. 
    Public pages can show name/categor/desc/location(city, state)
    Contact remains private 

    id: Primary key 
    owner_id: The employer who owns business 
    name: Business name 
    category: Business category, ie) Food Service
    city: City business is located in 
    state: Two-letter state code, for youth-labor rules. 
    zip_code: ZIP code, for distance search later 
    description: Short desc, optional 
    contact_email: Private contact email. NEVER displayed publicly 
    contact_phone: Private contact phone ALSO!! NEVER displayed publicly 
    verification_status: pending/approved/rejected
    created_at: When profile was est. 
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


    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    state = db.Column(db.String(2), nullable=False)
    zip_code = db.Column(db.String(10), nullable=False)

    description=db.Column(db.Text)
    contact_email = db.Column(db.String(255))
    contact_phone = db.Column(db.String(30))

    verification_status = db.Column(
        db.String(20), nullable=False, default=VERIFICATION_PENDING 

    )

    owner = db.relationship(
        "User", backref=db.backref("business", uselist=False)
    )

    @property  
    def is_verified(self) -> bool: 
        """Returns true if admin approves. """
        return self.verification_status == self.VERIFICATION_APPROVED
    
    @property 
    def location(self) ->str: 
        """Returns public location. ie) "Los Angeles, CA" """
                    
        return f"{self.city}, {self.state}"

