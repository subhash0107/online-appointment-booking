import os
from datetime import date, time, timedelta
import pytest

from app import create_app
from extensions import db
from models import User, Doctor, DoctorAvailability, Appointment


class TestConfig:
    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def app():
    application = create_app(TestConfig)
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, email="patient@example.com"):
    return client.post("/register", data={
        "full_name": "Test Patient",
        "email": email,
        "phone": "9876543210",
        "date_of_birth": "1995-05-10",
        "password": "Password123",
        "confirm_password": "Password123",
    }, follow_redirects=True)


def login(client, email="patient@example.com", password="Password123"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


def test_registration_and_login(client, app):
    response = register(client)
    assert response.status_code == 200
    assert b"Registration successful" in response.data
    with app.app_context():
        assert User.query.filter_by(email="patient@example.com").first()
    response = login(client)
    assert b"Welcome" in response.data
    assert b"Patient dashboard" in response.data


def test_role_permissions(client):
    register(client)
    login(client)
    assert client.get("/admin/dashboard").status_code == 403
    client.get("/logout")
    login(client, "doctor1@medicare.demo", "Doctor123!")
    assert client.get("/doctor/dashboard").status_code == 200
    assert client.get("/dashboard").status_code == 403


def test_doctor_search(client):
    response = client.get("/doctors?name=Maya&location=Hyderabad")
    assert response.status_code == 200
    assert b"Dr. Maya Sharma" in response.data


def test_appointment_creation_and_double_booking(client, app):
    register(client)
    login(client)
    with app.app_context():
        doctor = Doctor.query.first()
        selected_date = date.today() + timedelta(days=1)
        availability = DoctorAvailability.query.filter_by(doctor_id=doctor.id).filter(
            DoctorAvailability.available_date == selected_date
        ).first()
        if not availability:
            db.session.add(DoctorAvailability(
                doctor_id=doctor.id, available_date=selected_date,
                start_time=time(9, 0), end_time=time(10, 0),
                slot_duration=30, is_active=True,
            ))
            db.session.commit()
        doctor_id = doctor.id
        patient_id = User.query.filter_by(email="patient@example.com").first().id

    payload = {
        "patient_name": "Test Patient",
        "phone": "9876543210",
        "email": "patient@example.com",
        "appointment_date": selected_date.isoformat(),
        "appointment_time": "09:00",
        "reason": "Routine consultation",
    }
    response = client.post("/book/%d" % doctor_id, data=payload, follow_redirects=False)
    assert response.status_code == 302
    with app.app_context():
        assert Appointment.query.filter_by(patient_id=patient_id).first() is not None

    response = client.post("/book/%d" % doctor_id, data=payload)
    assert response.status_code == 200
    with app.app_context():
        assert Appointment.query.filter_by(patient_id=patient_id).count() == 1


def test_cancel_and_reschedule(client, app):
    register(client)
    login(client)
    with app.app_context():
        user = User.query.filter_by(email="patient@example.com").first()
        doctor = Doctor.query.first()
        appointment = Appointment(
            appointment_code="MC-TEST0001",
            patient_id=user.id,
            doctor_id=doctor.id,
            appointment_date=date.today() + timedelta(days=1),
            appointment_time=time(10, 0),
            status="Pending",
        )
        db.session.add(appointment)
        db.session.commit()
        appointment_id = appointment.id
        doctor_id = doctor.id

    response = client.post("/appointment/%d/cancel" % appointment_id, follow_redirects=True)
    assert b"Appointment cancelled" in response.data
    with app.app_context():
        db.session.get(Appointment, appointment_id).status = "Pending"
        db.session.commit()
        availability = DoctorAvailability.query.filter_by(doctor_id=doctor_id).first()
        new_date = availability.available_date
    response = client.post("/appointment/%d/reschedule" % appointment_id, data={
        "appointment_date": new_date.isoformat(),
        "appointment_time": "09:30",
    }, follow_redirects=True)
    assert response.status_code == 200
