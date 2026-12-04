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


def test_http_itinerary_create_and_edit(app, client):
    with app.app_context():
        u = User(name="ItinHTTP", email="itinhttp@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()

    client.post('/auth/login', data={'email': 'itinhttp@test.com', 'password': 'pass123'})
    s = (date.today() + timedelta(days=10)).strftime('%Y-%m-%d')
    e = (date.today() + timedelta(days=12)).strftime('%Y-%m-%d')
    res = client.post('/itinerary/create', data={'title': 'Coorg Coffee Run', 'start_date': s, 'end_date': e, 'estimated_budget': 18000}, follow_redirects=True)
    assert b'Coorg Coffee Run' in res.data

    with app.app_context():
        tid = Trip.query.filter_by(title='Coorg Coffee Run').first().id

    res_edit = client.post(f'/itinerary/{tid}/edit', data={'title': 'Coorg Updated', 'start_date': s, 'end_date': e, 'estimated_budget': 22000}, follow_redirects=True)
    assert b'Coorg Updated' in res_edit.data


def test_http_activity_add_delete_and_trip_delete(app, client):
    with app.app_context():
        u = User(name="ItinAct", email="itinact@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        t, _ = ItineraryService.create_trip(u.id, "Ooty Escape", None, date.today() + timedelta(days=3), date.today() + timedelta(days=4))
        tid = t.id

    client.post('/auth/login', data={'email': 'itinact@test.com', 'password': 'pass123'})
    res_add = client.post(f'/itinerary/{tid}/activity/add', data={'day_number': 1, 'activity': 'Botanical Garden', 'start_time': '10:00 AM'}, follow_redirects=True)
    assert b'Botanical Garden' in res_add.data

    with app.app_context():
        iid = Itinerary.query.filter_by(trip_id=tid).first().id

    res_del_act = client.post(f'/itinerary/activity/{iid}/delete', follow_redirects=True)
    assert b'Activity removed' in res_del_act.data

    res_del_trip = client.post(f'/itinerary/{tid}/delete', follow_redirects=True)
    assert b'deleted' in res_del_trip.data


def test_itinerary_summary_json_endpoint(app):
    client = app.test_client()
    with app.app_context():
        u = User(name="SumItin", email="sumitin@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        t, _ = ItineraryService.create_trip(u.id, "Summary Trip", None, date.today() + timedelta(days=2), date.today() + timedelta(days=4))
        ItineraryService.add_activity(t.id, 1, "Beach Walk")
        tid = t.id

    client.post('/auth/login', data={'email': 'sumitin@example.com', 'password': 'pass123'})
    res = client.get(f'/itinerary/{tid}/summary')
    assert res.status_code == 200
    assert res.get_json()['duration_days'] == 3


def test_http_empty_trip_title_rejected(app):
    client = app.test_client()
    with app.app_context():
        u = User(name="NoTitleU", email="notitle@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()

    client.post('/auth/login', data={'email': 'notitle@example.com', 'password': 'pass123'})
    s = (date.today() + timedelta(days=2)).strftime('%Y-%m-%d')
    e = (date.today() + timedelta(days=3)).strftime('%Y-%m-%d')
    res = client.post('/itinerary/create', data={'title': '   ', 'start_date': s, 'end_date': e}, follow_redirects=True)
    assert b'Trip title is required' in res.data


def test_itinerary_activity_toggle_blocked_for_other_user(app):
    with app.app_context():
        owner = User(name='OwnerTrav', email='ownertrav@test.com', role='traveler', status='active')
        owner.set_password('pass123')
        other = User(name='Intruder', email='intruder@test.com', role='traveler', status='active')
        other.set_password('pass123')
        db.session.add_all([owner, other])
        db.session.commit()

        trip, _ = ItineraryService.create_trip(
            owner.id, 'Owner Plan', None, date.today() + timedelta(days=2), date.today() + timedelta(days=4), 15000.0
        )
        act, _ = ItineraryService.add_activity(trip.id, 1, 'Museum Visit')
        ok, _ = ItineraryService.toggle_activity(act.id, other.id)
        assert ok is False
