# TripMate – Smart Travel Planning & Booking Platform

[![Python](https://img.shields.io/badge/Python-3.11-D95D39.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-2A9D8F.svg)](https://flask.palletsprojects.com)
[![Tests](https://img.shields.io/badge/Tests-90_Passing-2A9D8F.svg)](#-automated-test-coverage)
[![CI](https://github.com/Radhika-Thiriveedhi/Trip-mate-website-3/actions/workflows/ci.yml/badge.svg)](https://github.com/Radhika-Thiriveedhi/Trip-mate-website-3/actions/workflows/ci.yml)

> A full-stack, enterprise-grade travel management and booking platform built with Python, Flask, SQLAlchemy, SQLite, Bootstrap 5, and custom humanized styling.

---

## 🧭 Project Overview

**TripMate** is a unified, multi-sided travel management platform designed to replace fragmented booking sites, uncoordinated notes, and disconnected spreadsheets. It centralizes:
- **Destinations & Sightseeing Catalogs**: Comprehensive guides, best visiting seasons, estimated expenses, and top attractions.
- **Handcrafted Travel Packages**: Detailed inclusions/exclusions, hotel specifications, private cab transfers, activities, and real capacity enforcement.
- **Day-by-Day Interactive Itinerary Planner**: Hourly activity scheduling, locations, instructions, and interactive completion tracking.
- **Accommodations & Room Inventories**: Boutique properties, room categories, nightly rates, and overlap-checked availability.
- **Intercity Transit Booking**: Internal bus, cab, and rail listings.
- **Live Travel Budget Management**: Target budgets vs. category-wise expenses (Hotel, Transportation, Food, Activities, Other) with real variance metrics.
- **Verified Customer Reviews**: Community ratings and feedback from verified travelers.
- **Analytics & Platform Control**: Real-time revenue reporting, user moderation, and booking tracking.

---

## 🎨 Humanized Design System (No AI-Blue)

As requested, the interface deliberately **avoids cold, generic AI-blue palettes**. Instead, TripMate features a warm, bespoke, editorial visual identity:
- **Primary Color**: Warm Terracotta / Sunset Ochre (`#D95D39`, `#C24C29`)
- **Secondary Color**: Deep Forest Sage / Warm Teal (`#2A9D8F`)
- **Accent Color**: Golden Sand / Warm Honey (`#E5A823`)
- **Neutrals**: Warm Alabaster (`#FAF8F5`), Deep Slate Stone (`#1E252D`), Soft Cream borders (`#ECE7DF`)
- **Typography**: `Plus Jakarta Sans` for clean reading paired with `Outfit` for editorial headings.

---

## 👥 4 Distinct User Roles & Demo Credentials

TripMate features dedicated role-based access control (RBAC). For fast testing and grading, 1-click login buttons are embedded in the top banner and login page:

| Role | Email | Password | Primary Capabilities |
|---|---|---|---|
| **Administrator** | `admin@tripmate.com` | `admin123` | Platform oversight, user moderation, destination management, global booking audit, GMV metrics. |
| **Travel Agent** | `agent@tripmate.com` | `agent123` | Create & publish tour packages, manage booking requests, track traveler rosters & earnings. |
| **Hotel Partner** | `hotel@tripmate.com` | `hotel123` | Register hotel properties, configure room types, manage availability, review guest reservations. |
| **Traveler** | `traveler@tripmate.com` | `traveler123` | Explore destinations, book packages, construct day-wise itineraries, track budgets & expenses. |

---

## 📂 Project Architecture

```text
TRIPMATE/
├── app/
│   ├── __init__.py               # Flask app factory, blueprint registration & template filters
│   ├── extensions.py             # SQLAlchemy and LoginManager instances
│   ├── models.py                 # 21 relational database models
│   ├── auth/                     # Authentication & role-switch routes
│   ├── admin/                    # Platform control panel & analytics
│   ├── traveler/                 # Customer dashboard, saved wishlist & settings
│   ├── agents/                   # Tour package builder & booking management
│   ├── hotels/                   # Hotel partner properties & reservation system
│   ├── destinations/             # Destination directory & sightseeing places
│   ├── packages/                 # Public packages, details & booking checkout
│   ├── itinerary/                # Day-by-day interactive itinerary builder
│   ├── bookings/                 # Booking confirmations, vouchers & cancellations
│   ├── transportation/           # Intercity cabs, buses, and trains
│   ├── budget/                   # Budget vs. actual expense tracker
│   ├── reviews/                  # Verified traveler reviews & star ratings
│   ├── notifications/            # User alerts & booking updates
│   ├── reports/                  # Analytics & revenue charts
│   ├── services/
│   │   ├── booking_service.py    # Capacity deductions, server pricing & cancellation refunds
│   │   ├── itinerary_service.py  # Itinerary builder & activity toggles
│   │   ├── availability_service.py # Overlap checks for hotel inventory
│   │   ├── budget_service.py     # Expense category breakdown & variance
│   │   ├── notification_service.py
│   │   └── report_service.py
│   ├── utils/
│   │   ├── decorators.py         # Role-based access control (@traveler_required, etc.)
│   │   ├── validators.py         # Date & capacity validation
│   │   ├── helpers.py            # Currency (₹ INR) & date formatters
│   │   └── file_upload.py        # Safe image upload handler
│   ├── templates/                # Responsive HTML5 templates (Bootstrap 5)
│   └── static/                   # CSS, JS, and image assets
├── scripts/
│   ├── seed_data.py              # Seeds realistic destinations, packages, hotels, trips & budgets
│   └── create_admin.py           # Admin account generator
├── tests/                        # Pytest automated test suite
├── config.py                     # Development, testing, and production configurations
├── run.py                        # Application entry point
└── requirements.txt              # Project dependencies
```

---

## ⚡ Getting Started

### 1. Set Up Environment & Install Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Seed Real-World Sample Data
Run the comprehensive seed script to initialize the SQLite database (`instance/tripmate.db`) with Goa, Manali, Kerala, Jaipur, and Ooty packages, hotels, sample trips, itineraries, budgets, and preconfigured demo accounts:
```bash
python scripts/seed_data.py
```

### 3. Run the Development Server
```bash
python run.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

### 4. Run Automated Test Suite
```bash
python -m pytest -v
python scripts/verify_platform.py
```

---

## 🛡️ Business Rules Enforced
1. **Server-Side Pricing**: Package totals and hotel reservation sums are calculated on the server to prevent client-side manipulation.
2. **Capacity Enforcement**: A traveler cannot book a package if spots are insufficient; cancelling automatically restores the spots.
3. **Room Availability**: Overlapping check-in and check-out dates are checked against active room inventory to prevent double-booking.
4. **Budget Accounting**: Real expense logs calculate live remaining balances against estimated budgets across 6 categories.

---

## 📚 Additional Documentation
- [System Architecture & ERD](docs/ARCHITECTURE.md)
- [Routes & API Reference](docs/ROUTES.md)
- [4-Role Workflows Guide](docs/WORKFLOWS.md)
- [Developer Setup Guide](docs/DEVELOPER_GUIDE.md)
- [JSON API Reference](docs/API_REFERENCE.md)
- [Contributing Guidelines](CONTRIBUTING.md) • [Code of Conduct](CODE_OF_CONDUCT.md) • [Security Policy](SECURITY.md)

---

## 📄 PDF Exports & Data Import
- **Booking Voucher PDF**: Click **Download PDF** on any booking detail page (`/bookings/<id>/pdf`).
- **Expense Report PDF**: Click **Export PDF** on the Trip Budget dashboard or expenses page (`/budget/trips/<id>/pdf`).
- **Import Destinations CLI**:
  ```bash
  python scripts/import_destinations.py
  ```

## 🧪 Automated Test Coverage
Test modules under `tests/` verify Authentication, RBAC, Destinations, Packages, Bookings & Cancellations, Itineraries, Hotel Overlap Availability, Transportation, Budgets & PDFs, Reviews, Notifications, Admin Governance, and Reports.
- [Release Changelog (v1.0.0)](CHANGELOG.md)
- [Project Contributors](CONTRIBUTORS.md)

### Recent JSON APIs
- `GET /notifications/api/unread-count` — Authenticated unread alerts count
- `GET /reviews/api/summary` — Aggregate review count and average rating
- `GET /budget/api/trips/<trip_id>/summary` — Owner-scoped trip budget summary
- `GET /destinations/api/list?category=<name>` — Category-filtered destination feed
