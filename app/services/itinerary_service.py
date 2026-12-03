from app.extensions import db
from app.models import Trip, Itinerary, TripBudget
from app.utils.validators import validate_dates


class ItineraryService:
    @staticmethod
    def create_trip(traveler_id, title, destination_id, start_date, end_date, estimated_budget=25000.0, notes=None):
        """
        Creates a trip with initial budget and date validation.
        """
        if not title or not str(title).strip():
            return None, "Trip title is required."

        is_valid, err = validate_dates(start_date, end_date)
        if not is_valid:
            return None, err

        trip = Trip(
            traveler_id=traveler_id,
            destination_id=destination_id,
            title=title,
            start_date=start_date,
            end_date=end_date,
            notes=notes,
            status='planned'
        )
        db.session.add(trip)
        db.session.flush()

        # Initialize Trip Budget
        budget = TripBudget(
            trip_id=trip.id,
            estimated_budget=max(float(estimated_budget or 25000.0), 500.0)
        )
        db.session.add(budget)
        db.session.commit()

        return trip, None

    @staticmethod
    def add_activity(trip_id, day_number, activity, location=None, start_time="09:00 AM", notes=None):
        """Adds a day-wise activity to an itinerary."""
        if not activity or not str(activity).strip():
            return None, "Activity description is required."

        trip = db.session.get(Trip, trip_id)
        if not trip:
            return None, "Trip not found."

        day_num = int(day_number)
        max_days = trip.duration_days
        if day_num < 1 or day_num > max(max_days, 1):
            day_num = min(max(day_num, 1), max_days)

        item = Itinerary(
            trip_id=trip.id,
            day_number=day_num,
            activity=activity,
            location=location,
            start_time=start_time,
            notes=notes,
            is_completed=False
        )
        db.session.add(item)
        db.session.commit()
        return item, None

    @staticmethod
    def toggle_activity(item_id, traveler_id):
        """Toggles itinerary completion status."""
        item = db.session.get(Itinerary, item_id)
        if not item or item.trip.traveler_id != traveler_id:
            return False, "Unauthorized or item not found."

        item.is_completed = not item.is_completed
        db.session.commit()
        return True, item.is_completed
