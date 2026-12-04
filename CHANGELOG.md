# Changelog

## [1.0.0] - 2026-12-02
### Added
- Complete 4-role TripMate ecosystem (Traveler, Travel Agent, Hotel Partner, Admin).
- Warm terracotta/sage/sand humanized UI design system with accessible focus rings.
- Destination catalog with attractions, category pages, JSON API, and CLI importer.
- Package booking engine with server-side pricing, capacity checks, and 90% refund cancellations.
- Hotel PMS with overlapping date inventory protection.
- Day-wise interactive itinerary planner and live category budget tracker.
- ReportLab PDF generators for booking vouchers and trip expense reports.
- Comprehensive pytest test suite across all modules.

## [1.1.0] - 2026-12-04
### Added
- Authenticated JSON endpoints: `/notifications/api/unread-count`, `/budget/api/trips/<trip_id>/summary`, and public `/reviews/api/summary`.
- Optional `?category=` filtering on `GET /destinations/api/list`.
- Extended unit, filter, print stylesheet, and RBAC test suites across reviews, notifications, bookings, budget, destinations, and reports.
