from datetime import date, datetime, timedelta
from uuid import uuid4
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import User, Doctor, Specialization, Appointment, DoctorAvailability
from forms import AppointmentForm, ProfileForm, RescheduleForm


patient_bp = Blueprint("patient", __name__)


def generate_slot_list(availabilities, selected_date):
    slots = []
    booked = {
        appointment.appointment_time
        for appointment in Appointment.query.filter_by(
            appointment_date=selected_date
        ).filter(Appointment.status != "Cancelled").all()
    }
    for availability in availabilities:
        if not availability.is_active or availability.available_date != selected_date:
            continue
        current = datetime.combine(selected_date, availability.start_time)
        end = datetime.combine(selected_date, availability.end_time)
        while current < end:
            time_value = current.time()
            if time_value not in booked:
                slots.append(time_value.strftime("%H:%M"))
            current += timedelta(minutes=availability.slot_duration)
    return sorted(set(slots))


@patient_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role != "patient":
        abort(403)
    appointments = Appointment.query.filter_by(patient_id=current_user.id).order_by(
        Appointment.appointment_date.desc(), Appointment.appointment_time.desc()
    ).all()
    today = date.today()
    upcoming = [a for a in appointments if a.appointment_date >= today and a.status != "Cancelled"]
    previous = [a for a in appointments if a.appointment_date < today or a.status in ("Cancelled", "Completed")]
    return render_template("patient_dashboard.html", upcoming=upcoming, previous=previous)


@patient_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if current_user.role != "patient":
        abort(403)
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        current_user.phone = form.phone.data.strip() if form.phone.data else None
        current_user.date_of_birth = form.date_of_birth.data
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("patient.dashboard"))
    return render_template("profile.html", form=form)


@patient_bp.route("/doctors")
def doctors():
    query = Doctor.query.join(Doctor.user).filter(Doctor.is_active.is_(True))
    name = request.args.get("name", "").strip()
    specialization = request.args.get("specialization", "").strip()
    hospital = request.args.get("hospital", "").strip()
    location = request.args.get("location", "").strip()
    fee = request.args.get("fee", "").strip()
    available_date = request.args.get("date", "").strip()

    if name:
        query = query.filter(User.full_name.ilike(f"%{name}%"))
    if specialization:
        query = query.join(Specialization).filter(Specialization.specialization_name.ilike(f"%{specialization}%"))
    if hospital:
        query = query.filter(Doctor.hospital_name.ilike(f"%{hospital}%"))
    if location:
        query = query.filter(Doctor.location.ilike(f"%{location}%"))
    if fee:
        try:
            query = query.filter(Doctor.consultation_fee <= float(fee))
        except ValueError:
            pass
    if available_date:
        try:
            selected = datetime.strptime(available_date, "%Y-%m-%d").date()
            query = query.filter(Doctor.availabilities.any(
                DoctorAvailability.available_date == selected,
                DoctorAvailability.is_active.is_(True),
            ))
        except ValueError:
            pass

    page = request.args.get("page", 1, type=int)
    doctors_page = query.paginate(page=page, per_page=6, error_out=False)
    specializations = Specialization.query.order_by(Specialization.specialization_name).all()
    return render_template("doctors.html", doctors_page=doctors_page, specializations=specializations)


@patient_bp.route("/doctor/<int:doctor_id>")
def doctor_profile(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor or not doctor.is_active:
        abort(404)
    return render_template("doctor_profile.html", doctor=doctor)


@patient_bp.route("/specializations")
def specializations():
    items = Specialization.query.order_by(Specialization.specialization_name).all()
    return render_template("specializations.html", specializations=items)


@patient_bp.route("/book/<int:doctor_id>", methods=["GET", "POST"])
@login_required
def book(doctor_id):
    if current_user.role != "patient":
        abort(403)
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor or not doctor.is_active:
        abort(404)

    form = AppointmentForm()
    date_query = request.args.get("date")
    if date_query and request.method == "GET":
        try:
            form.appointment_date.data = datetime.strptime(date_query, "%Y-%m-%d").date()
        except ValueError:
            pass
    form.patient_name.data = current_user.full_name
    form.phone.data = current_user.phone
    form.email.data = current_user.email
    selected_date = form.appointment_date.data
    if selected_date:
        slots = generate_slot_list(doctor.availabilities, selected_date)
        form.appointment_time.choices = [(slot, slot) for slot in slots]
    else:
        form.appointment_time.choices = []

    if form.validate_on_submit():
        if form.appointment_date.data < date.today():
            flash("Past appointment dates are not allowed.", "danger")
        else:
            slots = generate_slot_list(doctor.availabilities, form.appointment_date.data)
            if form.appointment_time.data not in slots:
                flash("That appointment slot is no longer available.", "danger")
            else:
                time_value = datetime.strptime(form.appointment_time.data, "%H:%M").time()
                appointment = Appointment(
                    appointment_code="MC-" + uuid4().hex[:8].upper(),
                    patient_id=current_user.id,
                    doctor_id=doctor.id,
                    appointment_date=form.appointment_date.data,
                    appointment_time=time_value,
                    reason=form.reason.data.strip() if form.reason.data else None,
                    status="Pending",
                )
                db.session.add(appointment)
                try:
                    db.session.commit()
                except IntegrityError:
                    db.session.rollback()
                    flash("That appointment slot was just booked. Please choose another.", "danger")
                else:
                    flash("Appointment confirmation ready.", "success")
                    return redirect(url_for("patient.confirmation", appointment_id=appointment.id))
    return render_template("book_appointment.html", doctor=doctor, form=form)


@patient_bp.route("/confirmation/<int:appointment_id>")
@login_required
def confirmation(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.patient_id != current_user.id:
        abort(404)
    return render_template("confirmation.html", appointment=appointment)


@patient_bp.route("/appointment/<int:appointment_id>/cancel", methods=["POST"])
@login_required
def cancel(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.patient_id != current_user.id:
        abort(404)
    appointment.status = "Cancelled"
    db.session.commit()
    flash("Appointment cancelled.", "info")
    return redirect(url_for("patient.dashboard"))


@patient_bp.route("/appointment/<int:appointment_id>/reschedule", methods=["GET", "POST"])
@login_required
def reschedule(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment or appointment.patient_id != current_user.id:
        abort(404)
    form = RescheduleForm()
    selected_date = form.appointment_date.data
    if selected_date:
        slots = generate_slot_list(appointment.doctor.availabilities, selected_date)
        form.appointment_time.choices = [(slot, slot) for slot in slots]
    else:
        form.appointment_time.choices = []
    if form.validate_on_submit():
        if form.appointment_date.data < date.today():
            flash("Past appointment dates are not allowed.", "danger")
        else:
            slots = generate_slot_list(appointment.doctor.availabilities, form.appointment_date.data)
            if form.appointment_time.data not in slots:
                flash("That slot is unavailable.", "danger")
            else:
                appointment.appointment_date = form.appointment_date.data
                appointment.appointment_time = datetime.strptime(form.appointment_time.data, "%H:%M").time()
                appointment.status = "Pending"
                try:
                    db.session.commit()
                except IntegrityError:
                    db.session.rollback()
                    flash("That slot was just booked.", "danger")
                else:
                    flash("Appointment rescheduled.", "success")
                    return redirect(url_for("patient.dashboard"))
    return render_template("reschedule.html", form=form, appointment=appointment)
