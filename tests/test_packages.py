import pytest
from app import create_app
from app.extensions import db
from app.models import User, Destination, TravelPackage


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


def test_package_management(app, client):
    with app.app_context():
        agent = User(name="Agent John", email="agent_john@example.com", role="agent")
        agent.set_password("agent123")
        dest = Destination(name="Kerala", state="Kerala", category="Nature", description="Backwaters")
        db.session.add_all([agent, dest])
        db.session.commit()

        pkg = TravelPackage(
            agent_id=agent.id,
            destination_id=dest.id,
            title="Kerala 5-Day Retreat",
            duration_days=5,
            duration_nights=4,
            price=18000.0,
            capacity=10,
            remaining_capacity=10
        )
        db.session.add(pkg)
        db.session.commit()

    res = client.get('/packages/')
    assert res.status_code == 200
    assert b'Kerala 5-Day Retreat' in res.data
