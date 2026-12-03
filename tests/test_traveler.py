import pytest
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        u = User(name="TravTest", email="travtest@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


def test_traveler_workspace_pages(app, client):
    client.post('/auth/login', data={'email': 'travtest@example.com', 'password': 'pass123'})
    for path in ['/traveler/dashboard', '/traveler/trips', '/traveler/saved', '/traveler/hotels', '/traveler/transport', '/traveler/reviews', '/traveler/settings']:
        assert client.get(path).status_code == 200
