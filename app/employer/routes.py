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

@bp.route("/business", methods=["GET", "POST"])
@decorators.role_required(_EMPLOYER)
def business(): 
    """Creates/edits employer's business profile"""
    existing = _owned_business()
    form = forms.BusinessForm(obj=existing)
    if existing is None and request.method == "GET": 
        form.contact_email.data = current_user.email 

    if request.method == "POST" and not form.validate():
        print("SENT:", repr(request.form.get("category")), "CHOICES:", form.category.choices)

    if form.validate_on_submit(): 
        record = existing 
        if record is None: 
            record = models.Business(owner_id=current_user.id)
            db.session.add(record)
        before = _business_identity(record) if existing else None 

        record.name = form.name.data 
        record.category = form.category.data
        record.city = form.city.data
        record.state = form.state.data
        record.zip_code = form.zip_code.data
        record.description = form.description.data or None 
        record.contact_email = form.contact_email.data
        record.contact_phone = form.contact_phone.data or None 

        reverify = (
            existing is not None 
            and record.is_verified 
            and _business_identity(record) != before 
        )

        if reverify: 
            record.verification_status = models.Business.VERIFICATION_PENDING
        try: 
            db.session.commit()
        except exc.IntegrityError: 
            db.session.rollback()
            flash("Your business was already saved. Please try again", "error")
            return redirect(url_for("employer.business"))
        
        if existing is None: 
            flash(
                "Business saved. FirstGigs reviews every new business before "
                "its jobs go live.", 
                "success",
            )
        elif reverify: 
            flash("Saved. Because you changed your business name or location, FirstGigs will review it again before your jobs show.",
                "info",)
        
        else: 
            flash("Business updated.", "success")
        return redirect(url_for("employer.dashboard"))
    return render_template(
        "employer/business_form.html", form=form, business=existing
    )

@bp.route("/jobs/new", methods=["GET", "POST"])
@decorators.role_required(_EMPLOYER)
def job_new(): 
    """New job gets created as a draft."""
    business = _owned_business()
    if business is None: 
        flash("Set yo your business before posting a job.", "info")
        return redirect(url_for("employer.business"))
    
    form = forms.JobForm(business=business)
    if form.validate_on_submit(): 
        job = models.Job(business_id=business.id, status=models.Job.STATUS_DRAFT)
        _apply_job_form(job, form)
        db.session.add(job)
        db.session.commit()
        flash("Draft saved. Preview it, then publish when you're ready.", "success")
        return redirect(url_for("employer.job_preview", job_id=job.id))
    
    return render_template("employer/job_form.html", form=form, job=None)

@bp.route("/jobs/<int:job_id>/preview")
@decorators.role_required(_EMPLOYER)
def job_preview(job_id: int): 
    """Shows how seekers will view the job."""
    job = _get_owned_job(job_id)
    return render_template(
        "employer/job_preview.html", job=job, today=dates.today()
    )

@bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@decorators.role_required(_EMPLOYER)
def job_edit(job_id: int): 
    """Edits a job that hasn't ended yet."""
    job = _get_owned_job(job_id)
    if not job.can_edit: 
        flash("This job can no longer be edited.", "error")
        return redirect(url_for("employer.dashboard"))
    
    form = forms.JobForm(obj=job, busienss=job.business, job=job)
    if form.validate_on_submit(): 
        _apply_job_form(job, form)
        db.session.commit()
        flash("Job updated", "success")
        return redirect(url_for("employer.job_preview", job_id=job.id))
    return render_template("employer/job_form.html", form=form, job=job)

@bp.route("/jobs/<int:job_id>/publish", methods=["POST"])
@decorators.role_required(_EMPLOYER)
def job_publish(job_id: int): 
    """Publishes a job, sends it for review if the business is new."""
    job = _get_owned_job(job_id)
    try: 
        job.publish(dates.today())
    except ValueError as error: 
        flash(str(error), "error")
    else: 
        db.session.commit()
        if job.status == models.Job.STATUS_ACTIVE: 
            flash("Your job is live.", "success")
        else: 
            flash(
                "Submitted. It will go live once FirstGigs approves your "
                "business.",
                "info",
            )
    
    return redirect(url_for("employer.dashboard"))

@bp.route("/jobs/<int:job_id>/close", methods=["POST"])
@decorators.role_required(_EMPLOYER)
def job_close(job_id: int): 
    """Ends a job."""
    job = _get_owned_job(job_id)
    try: 
        job.close()
    except ValueError as error: 
        flash(str(error), "error")
    else: 
        db.session.commit()
        flash("Job closed.", "info")
    return redirect(url_for("employer.dashboard"))

@bp.route("/jobs/<int:job_id>/delete", methods=["GET", "POST"])
@decorators.role_required(_EMPLOYER)
def job_delete(job_id: int): 
    """Asks for confirmation, deletes jobs that never went live."""
    job = _get_owned_job(job_id)
    if not job.can_delete: 
        flash(
            "Jobs that have been posted can't be deleted. Close it instead.", 
            "error",
        )
        return redirect(url_for("employer.dashboard"))
    if request.method == "POST": 
        db.session.delete(job)
        db.session.commit()
        flash("Job deleted.", "success")
        return redirect(url_for("employer.dashboard"))
    return render_template("employer/job_delete.html", job=job)

