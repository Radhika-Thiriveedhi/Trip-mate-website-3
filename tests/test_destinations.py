import pytest
from app import create_app
from app.extensions import db
from app.models import Destination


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


def test_destinations_listing_and_filter(app, client):
    with app.app_context():
        d1 = Destination(name="Goa", state="Goa", category="Beach", description="Beaches of Goa", estimated_budget=15000)
        d2 = Destination(name="Gulmarg", state="Kashmir", category="Mountain", description="Mountains of Gulmarg", estimated_budget=18000)
        db.session.add_all([d1, d2])
        db.session.commit()

    # Get list
    res = client.get('/destinations/')
    assert res.status_code == 200
    assert b'Goa' in res.data
    assert b'Gulmarg' in res.data

    # Filter by category
    res = client.get('/destinations/?category=Beach')
    assert res.status_code == 200
    assert b'Goa' in res.data
    assert b'Gulmarg' not in res.data

from app.models import DestinationPlace, User


def test_destination_details_and_attractions(app, client):
    with app.app_context():
        d = Destination(name="Ooty", state="Tamil Nadu", category="Hill Station", description="Tea hills", estimated_budget=14000)
        db.session.add(d)
        db.session.flush()
        p = DestinationPlace(destination_id=d.id, place_name="Botanical Gardens", description="Lush gardens")
        db.session.add(p)
        db.session.commit()
        dest_id = d.id

    res = client.get(f'/destinations/{dest_id}')
    assert res.status_code == 200
    assert b'Ooty' in res.data
    assert b'Botanical Gardens' in res.data
