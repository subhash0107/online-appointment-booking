from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from extensions import db
from models import Appointment, DoctorAvailability
from forms import DoctorAvailabilityForm


doctor_bp = Blueprint("doctor", __name__)


@doctor_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role != "doctor" or not current_user.doctor_profile:
        abort(403)
    doctor = current_user.doctor_profile
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(
        Appointment.appointment_date.desc(), Appointment.appointment_time.desc()
    ).all()
    return render_template("doctor_dashboard.html", doctor=doctor, appointments=appointments)


@doctor_bp.route("/appointment/<int:appointment_id>/<string:action>", methods=["POST"])
@login_required
def update_appointment(appointment_id, action):
    if current_user.role != "doctor" or not current_user.doctor_profile:
        abort(403)
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.doctor_id != current_user.doctor_profile.id:
        abort(404)
    allowed = {"confirm": "Confirmed", "cancel": "Cancelled", "complete": "Completed"}
    if action not in allowed:
        abort(400)
    appointment.status = allowed[action]
    db.session.commit()
    flash("Appointment status updated.", "success")
    return redirect(url_for("doctor.dashboard"))


@doctor_bp.route("/availability", methods=["GET", "POST"])
@login_required
def availability():
    if current_user.role != "doctor" or not current_user.doctor_profile:
        abort(403)
    doctor = current_user.doctor_profile
    form = DoctorAvailabilityForm()
    if form.validate_on_submit():
        try:
            start_time = datetime.strptime(form.start_time.data.strip(), "%H:%M").time()
            end_time = datetime.strptime(form.end_time.data.strip(), "%H:%M").time()
        except ValueError:
            flash("Use 24-hour time format, for example 09:00.", "danger")
        else:
            if end_time <= start_time:
                flash("End time must be after start time.", "danger")
            else:
                item = DoctorAvailability(
                    doctor_id=doctor.id,
                    available_date=form.available_date.data,
                    start_time=start_time,
                    end_time=end_time,
                    slot_duration=int(form.slot_duration.data),
                    is_active=True,
                )
                db.session.add(item)
                db.session.commit()
                flash("Availability added.", "success")
                return redirect(url_for("doctor.availability"))
    return render_template("doctor_availability.html", doctor=doctor, form=form,
                           availabilities=doctor.availabilities)
