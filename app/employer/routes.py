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

def _to_cents(amount: decimal.Decimal | None) -> int | None: 
    if amount is None: 
        return None 
    return int((amount * 100).to_integral_value())


def _apply_job_form(job: models.Job, form: forms.JobForm) -> None: 
    """Copies form values onto a job, one by one 
    fields get copied by hand instead of populate_obj,, status/business/timestamps are not set 
    from submitted form. """
    job.title = form.title.data
    job.category = form.category.data
    job.employment_type = form.employment_type.data
    job.description = form.description.data
    job.responsibilites = form.responsibilities.data
    job.skills = form.skills.data or None 
    job.min_age = form.min_age.data
    job.experience_required = form.experience_required.data
    job.schedule = form.schedule.data 
    job.pay_min_cents = _to_cents(form.pay_min.data)
    job.pay_max_cents = _to_cents(form.pay_max.data)
    job.deadline = form.deadline.data

def _business_identity(business: models.Business) -> tuple: 
    return (business.name, business.city, business.state, business.zip_code)


@bp.route("/")
@decorators.role_required(_EMPLOYER)
def dashboard(): 
    """Shows the employer's business and all of their jobs."""
    business = _owned_business()
    if business is None: 
        flash("Set up your business to start posting jobs.", "info")
        return redirect(url_for("employer.business"))
    jobs = db.session.scalars(
        db.select(models.Job)
        .where(models.Job.business_id == business.id)
        .order_by(models.Job.created_at.desc(), models.Job.id.desc())
    ).all()

    return render_template(
        "employer/dashboard.html", 
        business=business, 
        jobs=jobs, 
        today=dates.today(),
    )