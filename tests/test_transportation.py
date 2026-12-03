import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, TransportOption


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_transportation_filter(app, client):
    with app.app_context():
        t1 = TransportOption(provider_name="FastBus", type="Bus", source="Delhi", destination="Manali", price=1500, capacity=20, remaining_seats=20)
        t2 = TransportOption(provider_name="GoaCab", type="Cab", source="Goa Airport", destination="Baga", price=1000, capacity=4, remaining_seats=4)
        db.session.add_all([t1, t2])
        db.session.commit()

    res = client.get('/transportation/?type=Bus')
    assert b'FastBus' in res.data
    assert b'GoaCab' not in res.data


def test_transportation_seat_booking_and_exhaustion(app, client):
    with app.app_context():
        u = User(name="TransitTrav", email="transit@test.com", role="traveler", status="active")
        u.set_password("pass123")
        t = TransportOption(provider_name="Mountain Cab", type="Cab", source="Chandigarh", destination="Shimla", price=2500, capacity=2, remaining_seats=2)
        db.session.add_all([u, t])
        db.session.commit()
        tid = t.id

    client.post('/auth/login', data={'email': 'transit@test.com', 'password': 'pass123'})
    future = (date.today() + timedelta(days=5)).strftime('%Y-%m-%d')
    res = client.post(f'/transportation/{tid}/book', data={'travel_date': future, 'passengers': 2}, follow_redirects=True)
    assert b'Mountain Cab' in res.data

    with app.app_context():
        assert db.session.get(TransportOption, tid).remaining_seats == 0

    res_fail = client.post(f'/transportation/{tid}/book', data={'travel_date': future, 'passengers': 1}, follow_redirects=True)
    assert b'Only 0 seats remaining' in res_fail.data


def test_transportation_past_date_rejected(app, client):
    with app.app_context():
        u = User(name="PastTrans", email="pasttrans@example.com", role="traveler", status="active")
        u.set_password("pass123")
        t = TransportOption(provider_name="Express", type="Bus", source="Pune", destination="Goa", price=1200, capacity=20, remaining_seats=20)
        db.session.add_all([u, t])
        db.session.commit()
        tid = t.id

    client.post('/auth/login', data={'email': 'pasttrans@example.com', 'password': 'pass123'})
    past_date = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
    res = client.post(f'/transportation/{tid}/book', data={'travel_date': past_date, 'passengers': 1}, follow_redirects=True)
    assert b'cannot be in the past' in res.data


def test_transportation_api_list(app, client):
    with app.app_context():
        db.session.add(TransportOption(provider_name="API Bus", type="Bus", source="Hyderabad", destination="Goa", price=1600, capacity=30, remaining_seats=25))
        db.session.commit()

    res = client.get('/transportation/api/list')
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]['provider_name'] == 'API Bus'
