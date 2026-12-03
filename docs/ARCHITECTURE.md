# TripMate System Architecture

TripMate follows a modular Flask Blueprint + Service Layer pattern backed by SQLAlchemy and SQLite.

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ TRIPS : creates
    USERS ||--o{ BOOKINGS : makes
    USERS ||--o{ TRAVEL_PACKAGES : manages
    DESTINATIONS ||--o{ DESTINATION_PLACES : contains
    DESTINATIONS ||--o{ TRAVEL_PACKAGES : hosts
    TRIPS ||--o{ ITINERARIES : schedules
    TRIPS ||--|| TRIP_BUDGETS : tracks
    TRIPS ||--o{ EXPENSES : records
    TRAVEL_PACKAGES ||--o{ BOOKINGS : receives
    BOOKINGS ||--o{ BOOKING_TRAVELERS : includes
    BOOKINGS ||--o{ PAYMENTS : records
    HOTELS ||--o{ ROOM_TYPES : offers
    ROOM_TYPES ||--o{ HOTEL_RESERVATIONS : books
    TRANSPORT_OPTIONS ||--o{ TRANSPORT_BOOKINGS : reserves
    USERS ||--o{ REVIEWS : writes
    USERS ||--o{ NOTIFICATIONS : receives
```
