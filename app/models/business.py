"""Business profile model."""

from datetime import UTC, datetime 
from app.extensions import db 

class Business(db.Model): 
    """Represents an employer's business profile. 
    Public pages can show name/categor/desc/location(city, state)
    Contact remains private 

    """
    