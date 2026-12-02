import pytest
from datetime import date
from app import create_app
from app.extensions import db
from app.models import User, Trip
from app.services.budget_service import BudgetService


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_budget_and_expenses_tracking(app):
    with app.app_context():
        traveler = User(name="Budget Explorer", email="budget@test.com", role="traveler")
        traveler.set_password("pass")
        db.session.add(traveler)
        db.session.commit()

        from app.services.itinerary_service import ItineraryService
        trip, _ = ItineraryService.create_trip(
            traveler_id=traveler.id,
            title="Budget Goa Trip",
            destination_id=None,
            start_date=date.today(),
            end_date=date.today(),
            estimated_budget=25000.0
        )

        # Add expenses matching prompt example:
        # Hotel ₹6,000, Transportation ₹3,000, Food ₹2,000, Activities ₹2,000, Other ₹1,000 = Total ₹14,000
        BudgetService.add_expense(trip.id, 'Hotel', 6000.0, 'Resort', date.today())
        BudgetService.add_expense(trip.id, 'Transportation', 3000.0, 'Cab', date.today())
        BudgetService.add_expense(trip.id, 'Food', 2000.0, 'Shack Dinner', date.today())
        BudgetService.add_expense(trip.id, 'Activities', 2000.0, 'Cruising', date.today())
        BudgetService.add_expense(trip.id, 'Other', 1000.0, 'Souvenirs', date.today())

        summary = BudgetService.get_trip_budget_summary(trip.id)
        assert summary['estimated_budget'] == 25000.0
        assert summary['total_spent'] == 14000.0
        assert summary['remaining_budget'] == 11000.0
        assert summary['is_over_budget'] is False
