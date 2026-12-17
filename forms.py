from datetime import date
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, DateField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, ValidationError
from models import User


class RegistrationForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Mobile Number", validators=[DataRequired(), Length(min=7, max=25)])
    date_of_birth = DateField("Date of Birth", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Create Account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError("An account with this email already exists.")

    def validate_date_of_birth(self, field):
        if field.data and field.data >= date.today():
            raise ValidationError("Date of birth must be in the past.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class ProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Mobile Number", validators=[Optional(), Length(max=25)])
    date_of_birth = DateField("Date of Birth", validators=[Optional()])
    submit = SubmitField("Save Changes")


class AppointmentForm(FlaskForm):
    patient_name = StringField("Patient Name", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Phone Number", validators=[DataRequired(), Length(max=25)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    appointment_date = DateField("Appointment Date", validators=[DataRequired()])
    appointment_time = SelectField("Appointment Time", validators=[DataRequired()])
    reason = TextAreaField("Reason for Visit", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Confirm Appointment")


class RescheduleForm(FlaskForm):
    appointment_date = DateField("New Date", validators=[DataRequired()])
    appointment_time = SelectField("New Time", validators=[DataRequired()])
    submit = SubmitField("Reschedule")


class DoctorAvailabilityForm(FlaskForm):
    available_date = DateField("Available Date", validators=[DataRequired()])
    start_time = StringField("Start Time", validators=[DataRequired()])
    end_time = StringField("End Time", validators=[DataRequired()])
    slot_duration = SelectField("Slot Duration", choices=[("15", "15 minutes"), ("30", "30 minutes"), ("60", "60 minutes")], default="30")
    submit = SubmitField("Add Availability")
