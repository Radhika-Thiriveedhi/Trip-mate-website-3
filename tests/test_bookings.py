import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Destination, TravelPackage, Booking
from app.services.booking_service import BookingService


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_package_booking_capacity_and_pricing(app):
    with app.app_context():
        agent = User(name="Agent", email="agent@test.com", role="agent")
        agent.set_password("pass")
        traveler = User(name="Traveler", email="traveler@test.com", role="traveler")
        traveler.set_password("pass")
        dest = Destination(name="Goa", state="Goa", description="Beach")
        db.session.add_all([agent, traveler, dest])
        db.session.commit()

        pkg = TravelPackage(
            agent_id=agent.id,
            destination_id=dest.id,
            title="Goa Holiday",
            price=15000.0,
            capacity=2,
            remaining_capacity=2
        )
        db.session.add(pkg)
        db.session.commit()

        travelers_data = [
            {'name': 'Guest 1', 'age': 30, 'gender': 'Male', 'phone': '111'},
            {'name': 'Guest 2', 'age': 28, 'gender': 'Female', 'phone': '222'}
        ]

        # Valid booking
        booking, err = BookingService.create_package_booking(
            traveler_id=traveler.id,
            package_id=pkg.id,
            travel_date=date.today() + timedelta(days=10),
            travelers_data=travelers_data
        )
        assert err is None
        assert booking is not None
        assert booking.total_amount == 30000.0  # 15000 * 2
        assert pkg.remaining_capacity == 0

        # Attempt to overbook
        overbook_data = [{'name': 'Guest 3', 'age': 25, 'gender': 'Male'}]
        b2, err2 = BookingService.create_package_booking(
            traveler_id=traveler.id,
            package_id=pkg.id,
            travel_date=date.today() + timedelta(days=10),
            travelers_data=overbook_data
        )
        assert b2 is None
        assert "Insufficient spots" in err2

        # Cancellation restores capacity
        success, cancel_err = BookingService.cancel_booking(booking.id, traveler.id, "Change of plans")
        assert success is True
        assert pkg.remaining_capacity == 2
        assert booking.status == 'Cancelled'
        assert booking.cancellation.refund_amount == 27000.0  # 90%


def test_http_package_checkout_and_confirmation(app, client):
    with app.app_context():
        agent = User(name="AgentB", email="agentb@test.com", role="agent")
        agent.set_password("pass123")
        traveler = User(name="TravB", email="travb@test.com", role="traveler")
        traveler.set_password("pass123")
        dest = Destination(name="Goa", state="Goa", description="Beach")
        db.session.add_all([agent, traveler, dest])
        db.session.commit()

        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Goa Express", price=12000.0, capacity=5, remaining_capacity=5)
        db.session.add(pkg)
        db.session.commit()
        pid = pkg.id

    client.post('/auth/login', data={'email': 'travb@test.com', 'password': 'pass123'})
    future_date = (date.today() + timedelta(days=15)).strftime('%Y-%m-%d')
    res = client.post(f'/packages/{pid}/book', data={
        'travel_date': future_date,
        'travelers_count': 2,
        'payment_method': 'UPI',
        'traveler_name_0': 'Alice',
        'traveler_age_0': 29,
        'traveler_name_1': 'Bob',
        'traveler_age_1': 31
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'TRP-' in res.data
    with app.app_context():
        assert db.session.get(TravelPackage, pid).remaining_capacity == 3


def test_bookings_list_view(app, client):
    with app.app_context():
        traveler = User(name="ListTrav", email="listtrav@test.com", role="traveler")
        traveler.set_password("pass123")
        db.session.add(traveler)
        db.session.commit()

    client.post('/auth/login', data={'email': 'listtrav@test.com', 'password': 'pass123'})
    res = client.get('/bookings/')
    assert res.status_code == 200
    assert b'Package Bookings' in res.data


def test_booking_pdf_voucher_download(app, client):
    with app.app_context():
        agent = User(name="AgPDF", email="agpdf@test.com", role="agent")
        agent.set_password("pass123")
        trav = User(name="TrPDF", email="trpdf@test.com", role="traveler")
        trav.set_password("pass123")
        dest = Destination(name="Kerala", state="Kerala", description="Green")
        db.session.add_all([agent, trav, dest])
        db.session.commit()

        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Kerala PDF Tour", price=15000.0, capacity=5, remaining_capacity=5)
        db.session.add(pkg)
        db.session.commit()

        b, _ = BookingService.create_package_booking(trav.id, pkg.id, date.today() + timedelta(days=5), [{'name': 'TrPDF', 'age': 28}])
        bid = b.id

    client.post('/auth/login', data={'email': 'trpdf@test.com', 'password': 'pass123'})
    res = client.get(f'/bookings/{bid}/pdf')
    assert res.status_code == 200
    assert res.mimetype == 'application/pdf'
    assert res.data.startswith(b'%PDF')


def test_http_booking_cancellation_page_and_post(app, client):
    with app.app_context():
        agent = User(name="AgCan", email="agcan@test.com", role="agent")
        agent.set_password("pass123")
        trav = User(name="TrCan", email="trcan@test.com", role="traveler")
        trav.set_password("pass123")
        dest = Destination(name="Goa", state="Goa", description="Sun")
        db.session.add_all([agent, trav, dest])
        db.session.commit()
        pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title="Cancel Tour", price=10000.0, capacity=5, remaining_capacity=5)
        db.session.add(pkg)
        db.session.commit()
        b, _ = BookingService.create_package_booking(trav.id, pkg.id, date.today() + timedelta(days=5), [{'name': 'TrCan', 'age': 25}])
        bid = b.id

    client.post('/auth/login', data={'email': 'trcan@test.com', 'password': 'pass123'})
    assert client.get(f'/bookings/{bid}/cancel').status_code == 200
    res = client.post(f'/bookings/{bid}/cancel', data={'reason': 'Schedule conflict'}, follow_redirects=True)
    assert b'Cancelled' in res.data


def test_agent_update_booking_status(app, client):
    with app.app_context():
        ag = User(name="StatAg", email="statag@example.com", role="agent", status="active")
        ag.set_password("pass123")
        tr = User(name="StatTr", email="stattr@example.com", role="traveler", status="active")
        tr.set_password("pass123")
        d = Destination(name="Ooty", state="TN", description="Hills")
        db.session.add_all([ag, tr, d])
        db.session.commit()
        p = TravelPackage(agent_id=ag.id, destination_id=d.id, title="Stat Tour", price=12000.0, capacity=5, remaining_capacity=5)
        db.session.add(p)
        db.session.commit()
        b, _ = BookingService.create_package_booking(tr.id, p.id, date.today() + timedelta(days=5), [{'name': 'StatTr', 'age': 26}])
        bid = b.id

    client.post('/auth/login', data={'email': 'statag@example.com', 'password': 'pass123'})
    res = client.post(f'/agents/bookings/{bid}/update-status', data={'status': 'Completed'}, follow_redirects=True)
    assert b'updated to Completed' in res.data


def test_bookings_status_query_filter(app, client):
    with app.app_context():
        ag = User(name="FiltAg", email="filtag@example.com", role="agent", status="active")
        ag.set_password("pass123")
        tr = User(name="FiltTr", email="filttr@example.com", role="traveler", status="active")
        tr.set_password("pass123")
        d = Destination(name="Kochi", state="Kerala", description="Harbor")
        db.session.add_all([ag, tr, d])
        db.session.commit()
        p = TravelPackage(agent_id=ag.id, destination_id=d.id, title="Kochi Escape", price=9000.0, capacity=5, remaining_capacity=5)
        db.session.add(p)
        db.session.commit()
        b, _ = BookingService.create_package_booking(tr.id, p.id, date.today() + timedelta(days=4), [{'name': 'FiltTr', 'age': 29}])
        ref = b.booking_reference

    client.post('/auth/login', data={'email': 'filttr@example.com', 'password': 'pass123'})
    res_conf = client.get('/bookings/?status=Confirmed')
    assert res_conf.status_code == 200
    assert ref.encode() in res_conf.data
    res_canc = client.get('/bookings/?status=Cancelled')
    assert ref.encode() not in res_canc.data


def test_booking_confirmation_and_other_traveler_isolation(app, client):
    with app.app_context():
        ag = User(name="IsoAg", email="isoag@example.com", role="agent", status="active")
        ag.set_password("pass123")
        t1 = User(name="IsoT1", email="isot1@example.com", role="traveler", status="active")
        t1.set_password("pass123")
        t2 = User(name="IsoT2", email="isot2@example.com", role="traveler", status="active")
        t2.set_password("pass123")
        d = Destination(name="Hampi", state="Karnataka", description="Temples")
        db.session.add_all([ag, t1, t2, d])
        db.session.commit()
        p = TravelPackage(agent_id=ag.id, destination_id=d.id, title="Hampi Trail", price=8000.0, capacity=4, remaining_capacity=4)
        db.session.add(p)
        db.session.commit()
        b, _ = BookingService.create_package_booking(t1.id, p.id, date.today() + timedelta(days=6), [{'name': 'IsoT1', 'age': 27}])
        bid = b.id
        ref = b.booking_reference

    client.post('/auth/login', data={'email': 'isot1@example.com', 'password': 'pass123'})
    res_ok = client.get(f'/bookings/{bid}/confirmation')
    assert res_ok.status_code == 200
    assert ref.encode() in res_ok.data

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'isot2@example.com', 'password': 'pass123'})
    res_blocked = client.get(f'/bookings/{bid}/confirmation', follow_redirects=False)
    assert res_blocked.status_code == 302
