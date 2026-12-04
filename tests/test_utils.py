import pytest
from app import create_app
from app.extensions import db
from app.utils.helpers import format_currency, truncate_text, safe_int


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


def test_helper_functions():
    assert format_currency(18000) == "₹18,000"
    assert format_currency("bad") == "₹0"
    assert truncate_text("Hello world", 5) == "He..."
    assert safe_int("42") == 42
    assert safe_int("abc", 0) == 0


def test_public_pages_and_404(client):
    assert client.get('/').status_code == 200
    assert client.get('/about').status_code == 200
    assert client.get('/contact').status_code == 200
    res_404 = client.get('/nonexistent-route-xyz')
    assert res_404.status_code == 404
    assert b'404' in res_404.data


def test_health_endpoint(client):
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json()['status'] == 'ok'


def test_traveler_api_summary(app, client):
    from app.models import User
    with app.app_context():
        u = User(name="SumTrav", email="sumtrav@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()

    client.post('/auth/login', data={'email': 'sumtrav@example.com', 'password': 'pass123'})
    res = client.get('/traveler/api/summary')
    assert res.status_code == 200
    data = res.get_json()
    assert data['trips'] == 0
    assert data['bookings'] == 0


def test_date_and_reference_helpers():
    from app.utils.helpers import format_date, generate_reference
    assert format_date(None) == ""
    assert format_date("2026-12-10") == "10 Dec 2026"
    assert format_date("not-a-date") == "not-a-date"
    assert truncate_text(None) == ""
    ref1 = generate_reference("PKG")
    ref2 = generate_reference("PKG")
    assert ref1.startswith("PKG-") and ref1 != ref2
