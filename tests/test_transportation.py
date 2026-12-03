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
