# MediCare Connect

MediCare Connect is a complete Flask demonstration for online doctor appointment booking.

## Requirements

- Python 3.10 or newer
- pip

## Installation

```powershell
cd "C:\Users\subbu\OneDrive\Desktop\Appointment application\medicare_connect"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Demo accounts

- Admin: `admin@medicare.demo` / `Admin123!`
- Doctor: `doctor1@medicare.demo` / `Doctor123!`
- Patient: register a new account at `/register`

The database is created automatically in `instance/healthcare.db` and seeded with fictional demonstration doctor profiles.

## Features

- Patient registration and login
- Role-based patient, doctor, and administrator access
- Doctor search and specialization filtering
- Appointment booking, confirmation, cancellation, and rescheduling
- Server-side overlap prevention and SQLite active-slot uniqueness
- Doctor availability and appointment status management
- Administrator statistics and doctor activation controls

## Tests

```powershell
python -m pytest -q
```

Set `SECRET_KEY` and `DATABASE_URL` environment variables to override defaults. For MySQL, install an appropriate DB driver and set `DATABASE_URL` to a SQLAlchemy MySQL URL.
