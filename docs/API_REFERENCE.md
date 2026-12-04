# TripMate Architecture & JSON API Reference

## Service Layer Contracts

- **`BookingService`** (`app/services/booking_service.py`): Enforces package capacity deductions, server-side pricing, simulated payments, and 90% refund cancellations restoring spots.
- **`AvailabilityService`** (`app/services/availability_service.py`): Validates date-range overlap intervals (`existing.check_in < requested.check_out AND existing.check_out > requested.check_in`) against `RoomType.total_rooms`.
- **`ItineraryService`** (`app/services/itinerary_service.py`): Manages multi-day trips, day-wise activities, completion toggles, and owner authorization.
- **`BudgetService`** (`app/services/budget_service.py`): Computes category spend breakdowns, remaining budget, and over-budget indicators across 6 expense categories.
- **`ReportService`** (`app/services/report_service.py`): Aggregates revenue metrics across paid package bookings and hotel reservations and generates ReportLab PDF exports.

## Public & Authenticated JSON Endpoints

| Endpoint | Auth Scope | Purpose |
| --- | --- | --- |
| `GET /health` | Public | Service status check (`{'status': 'ok', 'service': 'TripMate'}`) |
| `GET /destinations/api/list` | Public | Destinations list with optional `?category=` filter |
| `GET /destinations/api/popular` | Public | Popular featured destinations JSON array |
| `GET /packages/api/list` | Public | Active travel packages list |
| `GET /packages/api/<id>` | Public | Detailed JSON package breakdown |
| `GET /hotels/api/list` | Public | Active hotel directory list |
| `GET /transportation/api/list` | Public | Intercity transport options JSON feed |
| `GET /reviews/api/summary` | Public | Aggregate review count and average star rating |
| `GET /notifications/api/unread-count` | Login | Authenticated unread notification counter |
| `GET /traveler/api/summary` | Traveler | Traveler trips and active bookings counts |
| `GET /itinerary/<trip_id>/summary` | Traveler/Admin | Trip completion percentage and spend totals |
| `GET /budget/api/trips/<trip_id>/summary` | Traveler | Owner-scoped budget variance summary |
