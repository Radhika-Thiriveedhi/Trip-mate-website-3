import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Hotel, RoomType
from app.services.availability_service import AvailabilityService


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_hotel_overlapping_room_availability(app):
    with app.app_context():
        partner = User(name="Hotelier", email="hotelier@test.com", role="hotel")
        partner.set_password("pass")
        traveler = User(name="Guest", email="guest@test.com", role="traveler")
        traveler.set_password("pass")
        db.session.add_all([partner, traveler])
        db.session.commit()

        hotel = Hotel(partner_id=partner.id, name="Sunset Resort", address="Beach Road", city="Goa", state="Goa")
        db.session.add(hotel)
        db.session.commit()

        room = RoomType(hotel_id=hotel.id, room_name="Villa", price_per_night=5000.0, capacity=2, total_rooms=1, available_rooms=1)
        db.session.add(room)
        db.session.commit()

        check_in = date.today() + timedelta(days=5)
        check_out = date.today() + timedelta(days=8)

        # First reservation (consumes the only available room)
        res1, err1 = AvailabilityService.book_hotel_room(
            traveler_id=traveler.id,
            room_type_id=room.id,
            check_in=check_in,
            check_out=check_out,
            rooms_count=1
        )
        assert err1 is None
        assert res1 is not None
        assert res1.total_amount == 15000.0  # 5000 * 3 nights

        # Second reservation on overlapping dates must fail
        overlap_check_in = date.today() + timedelta(days=6)
        overlap_check_out = date.today() + timedelta(days=9)
        res2, err2 = AvailabilityService.book_hotel_room(
            traveler_id=traveler.id,
            room_type_id=room.id,
            check_in=overlap_check_in,
            check_out=overlap_check_out,
            rooms_count=1
        )
        assert res2 is None
        assert "available" in err2
