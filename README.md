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

## Deploy on Render

This repository includes a Render Blueprint in `render.yaml`.

1. Sign in to [Render](https://render.com/) and connect the GitHub account that owns this repository.
2. Select **New +** → **Blueprint** and choose `subhash0107/online-appointment-booking`.
3. Review the `medicare-connect` web service and select **Apply**.
4. Wait for the first deployment, then open its `onrender.com` URL.

Render builds the Flask app with Gunicorn and generates a `SECRET_KEY` for the service. Future pushes to `main` deploy automatically.

The free service uses the included SQLite database on temporary storage. Its data can be lost when the service restarts or redeploys. This is for demonstration only: do not enter real patient information. Use persistent managed storage and production security configuration before handling real data.

## Demo accounts

- Admin: `admin@medicare.demo` / `Admin123!`
- Doctor: `doctor1@medicare.demo` / `Doctor123!`
- Patient: register a new account at `/register`

The local database is created automatically in `instance/healthcare.db` and seeded with fictional demonstration doctor profiles. These demo credentials are public and must never be reused for a real deployment.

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
