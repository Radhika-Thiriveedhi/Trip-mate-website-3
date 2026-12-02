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
