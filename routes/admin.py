from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from extensions import db
from models import User, Doctor, Specialization, Appointment


admin_bp = Blueprint("admin", __name__)


def require_admin():
    if current_user.role != "admin":
        abort(403)


@admin_bp.route("/dashboard")
@login_required
def dashboard():
    require_admin()
    statistics = {
        "patients": User.query.filter_by(role="patient").count(),
        "doctors": Doctor.query.count(),
        "appointments": Appointment.query.count(),
        "pending": Appointment.query.filter_by(status="Pending").count(),
        "confirmed": Appointment.query.filter_by(status="Confirmed").count(),
        "cancelled": Appointment.query.filter_by(status="Cancelled").count(),
    }
    return render_template(
        "admin_dashboard.html",
        statistics=statistics,
        patients=User.query.filter_by(role="patient").order_by(User.created_at.desc()).limit(20).all(),
        doctors=Doctor.query.order_by(Doctor.id.desc()).limit(20).all(),
        appointments=Appointment.query.order_by(Appointment.created_at.desc()).limit(20).all(),
        specializations=Specialization.query.order_by(Specialization.specialization_name).all(),
    )


@admin_bp.route("/doctor/<int:doctor_id>/toggle", methods=["POST"])
@login_required
def toggle_doctor(doctor_id):
    require_admin()
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        abort(404)
    doctor.is_active = not doctor.is_active
    db.session.commit()
    flash("Doctor status updated.", "success")
    return redirect(url_for("admin.dashboard"))
