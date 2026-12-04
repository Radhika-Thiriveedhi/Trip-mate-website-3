import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Destination, TravelPackage
from app.services.booking_service import BookingService
from app.services.report_service import ReportService


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_report_service_real_revenue_metrics(app):
    with app.app_context():
        agent = User(name="RepAgent", email="repagent@test.com", role="agent")
        agent.set_password("pass")
        trav = User(name="RepTrav", email="reptrav@test.com", role="traveler")
        trav.set_password("pass")
        dest = Destination(name="Goa", state="Goa", description="Sea")
        db.session.add_all([agent, trav, dest])
        db.session.commit()

        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Goa Rep", price=10000.0, capacity=10, remaining_capacity=10)
        db.session.add(pkg)
        db.session.commit()

        BookingService.create_package_booking(trav.id, pkg.id, date.today() + timedelta(days=5), [{'name': 'A', 'age': 25}, {'name': 'B', 'age': 26}])

        admin_m = ReportService.get_admin_metrics()
        agent_m = ReportService.get_agent_metrics(agent.id)
        assert admin_m['total_revenue'] == 20000.0
        assert agent_m['total_earnings'] == 20000.0
        assert agent_m['confirmed_bookings'] == 1


def test_reports_dashboard_route(app):
    client = app.test_client()
    with app.app_context():
        admin = User(name="RepAdmin", email="repadmin@test.com", role="admin", status="active")
        admin.set_password("pass123")
        db.session.add(admin)
        db.session.commit()

    client.post('/auth/login', data={'email': 'repadmin@test.com', 'password': 'pass123'})
    res = client.get('/reports/dashboard')
    assert res.status_code == 200
    assert b'Executive Platform Reports' in res.data


def test_reports_dashboard_blocks_anonymous_and_traveler(app):
    client = app.test_client()
    assert client.get('/reports/dashboard', follow_redirects=False).status_code == 302

    with app.app_context():
        trav = User(name="NoRepTrav", email="noreptrav@test.com", role="traveler", status="active")
        trav.set_password("pass123")
        db.session.add(trav)
        db.session.commit()

    client.post('/auth/login', data={'email': 'noreptrav@test.com', 'password': 'pass123'})
    res = client.get('/reports/dashboard', follow_redirects=False)
    assert res.status_code in (302, 403)
