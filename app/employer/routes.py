"""Employer pages, business profile + job mngmnt"""

import decimal 
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user 
from sqlalchemy import exc 

from app import dates, models 
from app.authorization import decorators 
from app.employer import bp, forms
from app.extensions import db


_EMPLOYER = models.User.ROLE_EMPLOYER 

def _owned_business() -> models.Business | None: 
    """Returns signed-in employer's business, or None if it has not yet been made."""
    return db.session.scalar(
        db.select(models.Business).where(
            models.Business.owner_id == current_user.id
        )
    )

def _get_owned_job(job_id: int) -> models.Job: 
    """Returns one of employer's own jobs/ 
    Every job route technically goes through this. Jobs that already belong
    to someone else get the same 404 as a DNE, so people can't learn which IDs are actually in use. 
    
    Args: 
        job_id: Job's primary key 

    Returns: 
        The job 

    Raises: 
        werkzeug.exceptions.NotFound: IF the job doesn't belong to this particular employer.
    
    """
    business = _owned_business() 
    job = db.session.get(models.Job, job_id)
    if business is None or job is None or job.business_id != business.id: 
        abort(404)
    return job 