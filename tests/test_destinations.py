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


def test_destination_favorite_toggle(app, client):
    with app.app_context():
        u = User(name="FavUser", email="fav@test.com", role="traveler", status="active")
        u.set_password("pass123")
        d = Destination(name="Jaipur", state="Rajasthan", category="Heritage", description="Palaces")
        db.session.add_all([u, d])
        db.session.commit()
        dest_id = d.id

    client.post('/auth/login', data={'email': 'fav@test.com', 'password': 'pass123'})
    res1 = client.post(f'/destinations/{dest_id}/favorite', follow_redirects=True)
    assert b'wishlist' in res1.data
    res2 = client.post(f'/destinations/{dest_id}/favorite', follow_redirects=True)
    assert b'Removed Jaipur' in res2.data


def test_destination_category_route(app, client):
    with app.app_context():
        d1 = Destination(name="Kovalam", state="Kerala", category="Beach", description="Lighthouse beach")
        d2 = Destination(name="Hampi", state="Karnataka", category="Heritage", description="Ruins")
        db.session.add_all([d1, d2])
        db.session.commit()

    res = client.get('/destinations/category/Heritage')
    assert res.status_code == 200
    assert b'Hampi' in res.data
    assert b'Kovalam' not in res.data


def test_destination_search_query(app, client):
    with app.app_context():
        d1 = Destination(name="Rishikesh", state="Uttarakhand", category="Nature", description="Yoga capital")
        d2 = Destination(name="Puri", state="Odisha", category="Beach", description="Coastal town")
        db.session.add_all([d1, d2])
        db.session.commit()

    res = client.get('/destinations/?q=Yoga')
    assert res.status_code == 200
    assert b'Rishikesh' in res.data
    assert b'Puri' not in res.data


def test_destinations_api_list(app, client):
    with app.app_context():
        db.session.add(Destination(name="Alleppey", state="Kerala", category="Nature", description="Canals", estimated_budget=15000))
        db.session.commit()

    res = client.get('/destinations/api/list')
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]['name'] == 'Alleppey'

from app.models import Favorite


def test_wishlist_single_record_invariant(app, client):
    with app.app_context():
        u = User(name="WishInv", email="wishinv@test.com", role="traveler", status="active")
        u.set_password("pass123")
        d = Destination(name="Darjeeling", state="WB", category="Hill Station", description="Tea")
        db.session.add_all([u, d])
        db.session.commit()
        uid, did = u.id, d.id

    client.post('/auth/login', data={'email': 'wishinv@test.com', 'password': 'pass123'})
    client.post(f'/destinations/{did}/favorite')
    with app.app_context():
        assert Favorite.query.filter_by(traveler_id=uid, destination_id=did).count() == 1


def test_destinations_api_popular(app, client):
    with app.app_context():
        db.session.add(Destination(name="GoaPop", state="Goa", category="Beach", description="Beach", is_popular=True))
        db.session.add(Destination(name="QuietTown", state="HP", category="Mountain", description="Quiet", is_popular=False))
        db.session.commit()

    res = client.get('/destinations/api/popular')
    assert res.status_code == 200
    names = [item['name'] for item in res.get_json()]
    assert 'GoaPop' in names
    assert 'QuietTown' not in names


def test_destinations_api_list_category_filter(app, client):
    with app.app_context():
        db.session.add(Destination(name="Varkala", state="Kerala", category="Beach", description="Cliffs"))
        db.session.add(Destination(name="Leh", state="Ladakh", category="Mountain", description="Passes"))
        db.session.commit()

    res_all = client.get('/destinations/api/list')
    assert len(res_all.get_json()) == 2

    res_beach = client.get('/destinations/api/list?category=Beach')
    names = [item['name'] for item in res_beach.get_json()]
    assert names == ['Varkala']
