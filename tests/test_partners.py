import pytest
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        ag = User(name="PartAg", email="partag@example.com", role="agent", status="active", company_name="Horizon Tours")
        ag.set_password("pass123")
        ht = User(name="PartHt", email="partht@example.com", role="hotel", status="active", company_name="Serene Stays")
        ht.set_password("pass123")
        db.session.add_all([ag, ht])
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


def test_agent_partner_routes(app, client):
    client.post('/auth/login', data={'email': 'partag@example.com', 'password': 'pass123'})
    for path in ['/agents/dashboard', '/agents/packages', '/agents/bookings', '/agents/customers', '/agents/earnings', '/agents/availability', '/agents/reports', '/agents/profile']:
        assert client.get(path).status_code == 200


def test_hotel_partner_routes(app, client):
    client.post('/auth/login', data={'email': 'partht@example.com', 'password': 'pass123'})
    for path in ['/hotels/dashboard', '/hotels/properties', '/hotels/rooms', '/hotels/reservations', '/hotels/customers', '/hotels/reports', '/hotels/settings']:
        assert client.get(path).status_code == 200
