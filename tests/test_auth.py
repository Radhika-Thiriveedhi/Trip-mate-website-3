import pytest
from app import create_app
from app.extensions import db
from app.models import User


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


def test_user_registration_and_login(client):
    # Register traveler
    res = client.post('/auth/register', data={
        'name': 'Test Traveler',
        'email': 'traveler_test@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'role': 'traveler'
    }, follow_redirects=True)
    assert res.status_code == 200

    # Check user in DB
    user = User.query.filter_by(email='traveler_test@example.com').first()
    assert user is not None
    assert user.role == 'traveler'
    assert user.check_password('password123')

    # Logout
    res = client.get('/auth/logout', follow_redirects=True)
    assert res.status_code == 200

    # Login
    res = client.post('/auth/login', data={
        'email': 'traveler_test@example.com',
        'password': 'password123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Traveler Portal' in res.data or b'Overview' in res.data


def test_duplicate_email_rejected(client):
    payload = {
        'name': 'User One',
        'email': 'dup@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'role': 'traveler'
    }
    client.post('/auth/register', data=payload, follow_redirects=True)
    client.get('/auth/logout')
    res = client.post('/auth/register', data=payload, follow_redirects=True)
    assert res.status_code == 200
    assert User.query.filter_by(email='dup@example.com').count() == 1


def test_invalid_password_login(app, client):
    with app.app_context():
        u = User(name='Auth User', email='authcheck@example.com', role='traveler', status='active')
        u.set_password('secret123')
        db.session.add(u)
        db.session.commit()

    res = client.post('/auth/login', data={
        'email': 'authcheck@example.com',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Invalid email or password' in res.data


def test_inactive_user_blocked(app, client):
    with app.app_context():
        u = User(name='Blocked User', email='blocked@example.com', role='traveler', status='inactive')
        u.set_password('secret123')
        db.session.add(u)
        db.session.commit()

    res = client.post('/auth/login', data={
        'email': 'blocked@example.com',
        'password': 'secret123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Sign In' in res.data


def test_forgot_and_reset_password_pages(client):
    assert client.get('/auth/forgot-password').status_code == 200
    res = client.post('/auth/forgot-password', data={'email': 'nobody@example.com'}, follow_redirects=True)
    assert res.status_code == 200
    assert client.get('/auth/reset-password').status_code == 200
