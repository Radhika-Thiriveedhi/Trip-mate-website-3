# TripMate Developer Guide

## 1. Environment Setup

Clone the repository and create a local Python 3.11+ environment:

```bash
python -m venv venv
venv\Scripts\activate      # Windows PowerShell
pip install -r requirements.txt
```

## 2. Database Seeding & Local Server

Initialize sample destinations, hotels, packages, trips, and demo users (`admin@tripmate.com`, `agent@tripmate.com`, `hotel@tripmate.com`, `traveler@tripmate.com`):

```bash
python scripts/seed_data.py
python run.py
```

Visit `http://127.0.0.1:5000` in a browser.

## 3. Running Automated Tests & Diagnostics

Run the full test suite (all tests execute cleanly against in-memory SQLite via `TestingConfig`):

```bash
python -m pytest -v
```

Run the platform health probe to verify blueprints, public pages, and JSON APIs:

```bash
python scripts/verify_platform.py
```

## 4. Environment Configuration Keys

- `SECRET_KEY`: Flask session signing secret in production deployments.
- `DATABASE_URL`: Optional SQLAlchemy connection URI (defaults to `instance/tripmate.db`).
- `FLASK_CONFIG`: Selects `development`, `testing`, or `production` from `config.py`.
