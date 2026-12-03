import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Trip, Itinerary
from app.services.itinerary_service import ItineraryService


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_itinerary_creation_and_activity_tracking(app):
    with app.app_context():
        traveler = User(name="Explorer", email="explorer@example.com", role="traveler")
        traveler.set_password("pass123")
        db.session.add(traveler)
        db.session.commit()

        start = date.today() + timedelta(days=5)
        end = start + timedelta(days=2)

        # Test valid trip creation
        trip, err = ItineraryService.create_trip(
            traveler_id=traveler.id,
            title="Goa Weekend Break",
            destination_id=None,
            start_date=start,
            end_date=end,
            estimated_budget=20000.0
        )
        assert err is None
        assert trip is not None
        assert trip.duration_days == 3

        # Add activities
        act1, _ = ItineraryService.add_activity(trip.id, 1, "Calangute Beach", location="Calangute", start_time="10:00 AM")
        act2, _ = ItineraryService.add_activity(trip.id, 2, "Fort Aguada", location="Aguada", start_time="09:00 AM")
        assert trip.itineraries.count() == 2

        # Toggle completion
        success, state = ItineraryService.toggle_activity(act1.id, traveler.id)
        assert success is True
        assert state is True
        assert trip.completion_percentage == 50


def test_past_start_date_rejected(app):
    with app.app_context():
        traveler = User(name="PastTrav", email="past@test.com", role="traveler")
        traveler.set_password("pass")
        db.session.add(traveler)
        db.session.commit()

        trip, err = ItineraryService.create_trip(
            traveler_id=traveler.id,
            title="Past Trip",
            destination_id=None,
            start_date=date.today() - timedelta(days=2),
            end_date=date.today() + timedelta(days=1)
        )
        assert trip is None
        assert "past" in err.lower()


def test_end_date_before_start_date_rejected(app):
    with app.app_context():
        traveler = User(name="InvTrav", email="inv@test.com", role="traveler")
        traveler.set_password("pass")
        db.session.add(traveler)
        db.session.commit()

        trip, err = ItineraryService.create_trip(
            traveler_id=traveler.id,
            title="Invalid Range",
            destination_id=None,
            start_date=date.today() + timedelta(days=5),
            end_date=date.today() + timedelta(days=2)
        )
        assert trip is None
        assert "earlier" in err.lower()
