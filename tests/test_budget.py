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

from datetime import timedelta
from app.models import Expense


def test_http_budget_add_and_delete_expense(app, client):
    with app.app_context():
        u = User(name="BudUser", email="buduser@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        t, _ = ItineraryService.create_trip(u.id, "Bud Trip", None, date.today() + timedelta(days=1), date.today() + timedelta(days=3), 10000.0)
        tid = t.id

    client.post('/auth/login', data={'email': 'buduser@test.com', 'password': 'pass123'})
    res = client.post(f'/budget/trips/{tid}/expenses/add', data={
        'category': 'Food',
        'amount': 1500,
        'description': 'Lunch Thali',
        'expense_date': date.today().strftime('%Y-%m-%d')
    }, follow_redirects=True)
    assert b'Lunch Thali' in res.data

    with app.app_context():
        eid = Expense.query.filter_by(trip_id=tid).first().id

    res_del = client.post(f'/budget/expenses/{eid}/delete', follow_redirects=True)
    assert b'Expense entry deleted' in res_del.data


def test_budget_pdf_export(app, client):
    with app.app_context():
        u = User(name="BudPDF", email="budpdf@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        t, _ = ItineraryService.create_trip(u.id, "PDF Trip", None, date.today() + timedelta(days=1), date.today() + timedelta(days=2), 15000.0)
        BudgetService.add_expense(t.id, 'Food', 1200.0, 'Dinner', date.today())
        tid = t.id

    client.post('/auth/login', data={'email': 'budpdf@test.com', 'password': 'pass123'})
    res = client.get(f'/budget/trips/{tid}/pdf')
    assert res.status_code == 200
    assert res.mimetype == 'application/pdf'
    assert res.data.startswith(b'%PDF')


def test_negative_budget_clamped_safely(app):
    with app.app_context():
        u = User(name="ClampBud", email="clampbud@test.com", role="traveler")
        u.set_password("pass")
        db.session.add(u)
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        t, _ = ItineraryService.create_trip(u.id, "Clamp Trip", None, date.today(), date.today(), -500.0)
        assert t.budget.estimated_budget == 500.0


def test_http_empty_expense_description_rejected(app, client):
    with app.app_context():
        u = User(name="EmptyDescU", email="emptydescu@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        t, _ = ItineraryService.create_trip(u.id, "Empty Desc Trip", None, date.today() + timedelta(days=1), date.today() + timedelta(days=2), 10000.0)
        tid = t.id

    client.post('/auth/login', data={'email': 'emptydescu@example.com', 'password': 'pass123'})
    res = client.post(f'/budget/trips/{tid}/expenses/add', data={'category': 'Food', 'amount': 500, 'description': '   '}, follow_redirects=True)
    assert b'description is required' in res.data


def test_budget_api_trip_summary_and_isolation(app, client):
    with app.app_context():
        u1 = User(name="BudOwner", email="budowner@test.com", role="traveler", status="active")
        u1.set_password("pass123")
        u2 = User(name="BudOther", email="budother@test.com", role="traveler", status="active")
        u2.set_password("pass123")
        db.session.add_all([u1, u2])
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        trip, _ = ItineraryService.create_trip(u1.id, "Owned Trip", None, date.today(), date.today() + timedelta(days=2), 12000.0)
        BudgetService.add_expense(trip.id, 'Food', 2500.0, 'Meals', date.today())
        tid = trip.id

    client.post('/auth/login', data={'email': 'budowner@test.com', 'password': 'pass123'})
    res = client.get(f'/budget/api/trips/{tid}/summary')
    assert res.status_code == 200
    payload = res.get_json()
    assert payload['total_spent'] == 2500.0
    assert payload['remaining_budget'] == 9500.0

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'budother@test.com', 'password': 'pass123'})
    assert client.get(f'/budget/api/trips/{tid}/summary').status_code == 404


def test_budget_over_budget_flag_when_expenses_exceed_limit(app):
    with app.app_context():
        u = User(name='OverUser', email='overbud@test.com', role='traveler', status='active')
        u.set_password('pass123')
        db.session.add(u)
        db.session.commit()
        from app.services.itinerary_service import ItineraryService
        trip, _ = ItineraryService.create_trip(u.id, 'Tight Budget', None, date.today(), date.today() + timedelta(days=1), 5000.0)
        BudgetService.add_expense(trip.id, 'Hotel', 6500.0, 'Suite upgrade', date.today())
        summary = BudgetService.get_trip_budget_summary(trip.id)
        assert summary['total_spent'] == 6500.0
        assert summary['remaining_budget'] == 0.0
        assert summary['is_over_budget'] is True
