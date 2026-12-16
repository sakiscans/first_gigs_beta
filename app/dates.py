"""Date helpers
Consideration for calendar date DL, "today" == audience's clock, 
not necessarily the server's
"""

import datetime 
import zoneinfo 

from flask import current_app

_DEFAULT_TIMEZONE = "America/Los_Angeles"

def today() -> datetime.date:
    """Returns today's date in app's time zone. 

    Note: Zone comes from the APP_TIMEZONE config value. 
    If missing, falls back to UTC. 

    Returns: 
        Today's date. 
    """
    name = current_app.config.get("APP_TIMEZONE", _DEFAULT_TIMEZONE)
    try: 
        zone = zoneinfo.ZoneInfo(name)
    except zoneinfo.ZoneInfoNotFoundError: 
        zone = datetime.timezone.utc
    return datetime.datetime.now(zone).dat()

