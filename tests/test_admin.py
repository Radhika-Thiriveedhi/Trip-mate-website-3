import pytest
from app import create_app
from app.extensions import db
from app.models import User, Destination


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


def test_admin_toggle_user_status_and_self_guard(app, client):
    with app.app_context():
        admin = User(name="SuperAdmin", email="super@test.com", role="admin", status="active")
        admin.set_password("pass123")
        trav = User(name="TargetUser", email="target@test.com", role="traveler", status="active")
        trav.set_password("pass123")
        db.session.add_all([admin, trav])
        db.session.commit()
        aid, tid = admin.id, trav.id

    client.post('/auth/login', data={'email': 'super@test.com', 'password': 'pass123'})
    client.post(f'/admin/users/{tid}/toggle-status', follow_redirects=True)
    with app.app_context():
        assert db.session.get(User, tid).status == 'inactive'

    res_self = client.post(f'/admin/users/{aid}/toggle-status', follow_redirects=True)
    assert b'cannot deactivate your own' in res_self.data


def test_admin_create_destination_and_analytics(app, client):
    with app.app_context():
        admin = User(name="Adm2", email="adm2@test.com", role="admin", status="active")
        admin.set_password("pass123")
        db.session.add(admin)
        db.session.commit()

    client.post('/auth/login', data={'email': 'adm2@test.com', 'password': 'pass123'})
    res = client.post('/admin/destinations/create', data={
        'name': 'Munnar',
        'state': 'Kerala',
        'category': 'Hill Station',
        'estimated_budget': 16000,
        'description': 'Tea mountains'
    }, follow_redirects=True)
    assert b'Munnar' in res.data
    assert client.get('/admin/analytics').status_code == 200
    assert client.get('/admin/transportation').status_code == 200


def test_admin_sub_consoles_render(app, client):
    with app.app_context():
        admin = User(name="AdmAll", email="admall@example.com", role="admin", status="active")
        admin.set_password("pass123")
        db.session.add(admin)
        db.session.commit()

    client.post('/auth/login', data={'email': 'admall@example.com', 'password': 'pass123'})
    for path in ['/admin/dashboard', '/admin/users', '/admin/agents', '/admin/hotels', '/admin/destinations', '/admin/packages', '/admin/bookings', '/admin/reviews', '/admin/settings']:
        assert client.get(path).status_code == 200


def test_admin_create_transport_option(app, client):
    with app.app_context():
        admin = User(name="AdmTrans", email="admtrans@example.com", role="admin", status="active")
        admin.set_password("pass123")
        db.session.add(admin)
        db.session.commit()

    client.post('/auth/login', data={'email': 'admtrans@example.com', 'password': 'pass123'})
    res = client.post('/admin/transportation', data={
        'provider_name': 'Deccan Coach',
        'type': 'Bus',
        'source': 'Hyderabad',
        'destination': 'Ooty',
        'price': 1400,
        'capacity': 35,
        'schedule': 'Daily 09:00 PM',
        'duration_estimate': '10 Hours'
    }, follow_redirects=True)
    assert b'Deccan Coach' in res.data
