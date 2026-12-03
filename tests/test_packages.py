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


def test_agent_create_package_route(app, client):
    with app.app_context():
        agent = User(name="Agent Two", email="agent2@test.com", role="agent", status="active")
        agent.set_password("pass123")
        dest = Destination(name="Manali", state="HP", category="Mountain", description="Snow")
        db.session.add_all([agent, dest])
        db.session.commit()
        dest_id = dest.id

    client.post('/auth/login', data={'email': 'agent2@test.com', 'password': 'pass123'})
    res = client.post('/agents/packages/create', data={
        'title': 'Manali Snow Escape',
        'destination_id': dest_id,
        'duration_days': 4,
        'duration_nights': 3,
        'price': 16000,
        'capacity': 15,
        'inclusions': 'Breakfast\nCab',
        'exclusions': 'Flights'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Manali Snow Escape' in res.data


def test_inactive_package_hidden(app, client):
    with app.app_context():
        agent = User(name="Agent Three", email="agent3@test.com", role="agent")
        agent.set_password("pass123")
        dest = Destination(name="Goa", state="Goa", category="Beach", description="Sun")
        db.session.add_all([agent, dest])
        db.session.commit()

        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Hidden Package", price=12000, capacity=5, remaining_capacity=5, is_active=False)
        db.session.add(pkg)
        db.session.commit()

    res = client.get('/packages/')
    assert b'Hidden Package' not in res.data


def test_packages_filter_by_price_and_query(app, client):
    with app.app_context():
        agent = User(name="Agent Four", email="agent4@test.com", role="agent")
        agent.set_password("pass123")
        dest = Destination(name="Goa", state="Goa", category="Beach", description="Sun")
        db.session.add_all([agent, dest])
        db.session.commit()

        p1 = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Budget Goa", price=10000, capacity=10, remaining_capacity=10)
        p2 = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Luxury Goa", price=45000, capacity=10, remaining_capacity=10)
        db.session.add_all([p1, p2])
        db.session.commit()

    res = client.get('/packages/?max_price=15000')
    assert b'Budget Goa' in res.data
    assert b'Luxury Goa' not in res.data

from app.models import PackageInclusion


def test_package_details_renders_inclusions(app, client):
    with app.app_context():
        agent = User(name="Agent Five", email="agent5@test.com", role="agent")
        agent.set_password("pass123")
        dest = Destination(name="Ooty", state="TN", category="Hill Station", description="Hills")
        db.session.add_all([agent, dest])
        db.session.commit()

        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Ooty Tea Tour", price=12500, capacity=10, remaining_capacity=10)
        db.session.add(pkg)
        db.session.flush()
        inc = PackageInclusion(package_id=pkg.id, description="Toy Train Tickets", type="inclusion")
        db.session.add(inc)
        db.session.commit()
        pid = pkg.id

    res = client.get(f'/packages/{pid}')
    assert res.status_code == 200
    assert b'Ooty Tea Tour' in res.data
    assert b'Toy Train Tickets' in res.data


def test_packages_api_list(app, client):
    with app.app_context():
        agent = User(name="ApiAg", email="apiag@test.com", role="agent")
        agent.set_password("pass")
        dest = Destination(name="Goa", state="Goa", category="Beach", description="Sun")
        db.session.add_all([agent, dest])
        db.session.commit()
        db.session.add(TravelPackage(agent_id=agent.id, destination_id=dest.id, title="API Goa", price=12000, capacity=8, remaining_capacity=8))
        db.session.commit()

    res = client.get('/packages/api/list')
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]['title'] == 'API Goa'


def test_agent_edit_package_capacity_sync(app, client):
    with app.app_context():
        ag = User(name="CapAg", email="capag@test.com", role="agent", status="active")
        ag.set_password("pass123")
        d = Destination(name="Goa", state="Goa", category="Beach", description="Sun")
        db.session.add_all([ag, d])
        db.session.commit()
        p = TravelPackage(agent_id=ag.id, destination_id=d.id, title="Cap Tour", price=12000, capacity=10, remaining_capacity=8)
        db.session.add(p)
        db.session.commit()
        pid, did = p.id, d.id

    client.post('/auth/login', data={'email': 'capag@test.com', 'password': 'pass123'})
    client.post(f'/agents/packages/{pid}/edit', data={
        'title': 'Cap Tour', 'destination_id': did, 'duration_days': 4, 'duration_nights': 3,
        'price': 12000, 'capacity': 15, 'is_active': '1'
    }, follow_redirects=True)
    with app.app_context():
        updated = db.session.get(TravelPackage, pid)
        assert updated.capacity == 15
        assert updated.remaining_capacity == 13


def test_package_api_detail(app, client):
    with app.app_context():
        ag = User(name="DetAg", email="detag@example.com", role="agent")
        ag.set_password("pass")
        d = Destination(name="Jaipur", state="Rajasthan", category="Heritage", description="Forts")
        db.session.add_all([ag, d])
        db.session.commit()
        p = TravelPackage(agent_id=ag.id, destination_id=d.id, title="Jaipur API", price=13500, capacity=10, remaining_capacity=9)
        db.session.add(p)
        db.session.commit()
        pid = p.id

    res = client.get(f'/packages/api/{pid}')
    assert res.status_code == 200
    data = res.get_json()
    assert data['title'] == 'Jaipur API'
    assert data['remaining_capacity'] == 9
