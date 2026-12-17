import os
from datetime import date, time, timedelta
from flask import Flask, render_template

from config import Config
from extensions import db, login_manager, csrf
from models import User, Specialization, Doctor, DoctorAvailability
from routes.auth import auth_bp
from routes.patient import patient_bp
from routes.doctor import doctor_bp
from routes.admin import admin_bp


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp, url_prefix="/doctor")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/")
    def index():
        featured = Doctor.query.filter_by(is_active=True).limit(6).all()
        specializations = Specialization.query.order_by(Specialization.specialization_name).all()
        return render_template("index.html", featured=featured, specializations=specializations)

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/contact")
    def contact():
        return render_template("contact.html")

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="Page not found."), 404

    with app.app_context():
        db.create_all()
        seed_demo_data()

    return app


def seed_demo_data():
    specialization_names = {
        "Cardiologist": "Diagnosis and treatment of heart and cardiovascular conditions.",
        "Dermatologist": "Care for skin, hair, and nail conditions.",
        "Pulmonologist": "Diagnosis and treatment of lung and respiratory conditions.",
        "Neurologist": "Care for brain, spine, and nervous system conditions.",
        "Rheumatologist": "Diagnosis and treatment of joint and autoimmune conditions.",
        "Urologist": "Care for urinary tract and related conditions.",
    }
    for name, description in specialization_names.items():
        if not Specialization.query.filter_by(specialization_name=name).first():
            db.session.add(Specialization(specialization_name=name, description=description))
    db.session.flush()

    if not User.query.filter_by(email="admin@medicare.demo").first():
        admin = User(full_name="MediCare Administrator", email="admin@medicare.demo", role="admin")
        admin.set_password("Admin123!")
        db.session.add(admin)

    demo_doctors = [
        ("Dr. Maya Sharma", "Cardiologist", "MD, DM Cardiology", 14, "Demo City Heart Clinic", "Hyderabad", 1200),
        ("Dr. Arun Mehta", "Cardiologist", "MBBS, MD, DM", 11, "Northside Demo Hospital", "Bengaluru", 1000),
        ("Dr. Rhea Kapoor", "Dermatologist", "MD Dermatology", 9, "ClearSkin Demo Clinic", "Chennai", 800),
        ("Dr. Vikram Rao", "Dermatologist", "MBBS, MD", 12, "Skin Wellness Demo Centre", "Pune", 900),
        ("Dr. Nisha Iyer", "Pulmonologist", "MD, DM Pulmonology", 10, "LungCare Demo Hospital", "Hyderabad", 950),
        ("Dr. Kabir Singh", "Pulmonologist", "MBBS, MD", 8, "Central Breathing Clinic", "Mumbai", 850),
        ("Dr. Leena Das", "Neurologist", "DM Neurology", 16, "NeuroCare Demo Institute", "Kolkata", 1400),
        ("Dr. Suresh Gupta", "Neurologist", "MBBS, MD, DM", 13, "Brain Health Demo Centre", "Delhi", 1250),
        ("Dr. Priya Menon", "Rheumatologist", "MD Rheumatology", 11, "JointCare Demo Clinic", "Kochi", 1100),
        ("Dr. Karan Patel", "Rheumatologist", "MBBS, MD", 7, "Movement Health Centre", "Ahmedabad", 750),
        ("Dr. Aditya Bose", "Urologist", "MCh Urology", 15, "Urology Demo Hospital", "Kolkata", 1300),
        ("Dr. Sana Khan", "Urologist", "MS, MCh", 9, "Metro Urology Clinic", "Lucknow", 950),
    ]
    for index, (name, spec_name, qualification, experience, hospital, location, fee) in enumerate(demo_doctors, start=1):
        email = "doctor%d@medicare.demo" % index
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(full_name=name, email=email, role="doctor", phone="900000%04d" % index)
            user.set_password("Doctor123!")
            db.session.add(user)
            db.session.flush()
            specialization = Specialization.query.filter_by(specialization_name=spec_name).first()
            doctor = Doctor(
                user_id=user.id,
                specialization_id=specialization.id,
                qualification=qualification,
                experience=experience,
                hospital_name=hospital,
                location=location,
                consultation_fee=fee,
                profile_image="https://placehold.co/400x400/e8f4ff/007bff?text=" + name.replace(" ", "+"),
                is_active=True,
            )
            db.session.add(doctor)
            db.session.flush()
            for day_offset in (1, 2, 3, 5, 7):
                db.session.add(DoctorAvailability(
                    doctor_id=doctor.id,
                    available_date=date.today() + timedelta(days=day_offset),
                    start_time=time(9, 0),
                    end_time=time(12, 0),
                    slot_duration=30,
                    is_active=True,
                ))
    db.session.commit()


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
