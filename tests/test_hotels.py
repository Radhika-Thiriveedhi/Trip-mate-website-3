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


def test_hotel_partner_create_property_and_room(app, client):
    with app.app_context():
        partner = User(name="HotPart", email="hotpart@test.com", role="hotel", status="active")
        partner.set_password("pass123")
        db.session.add(partner)
        db.session.commit()

    client.post('/auth/login', data={'email': 'hotpart@test.com', 'password': 'pass123'})
    res_prop = client.post('/hotels/properties/create', data={'name': 'Palm Haven', 'city': 'Goa', 'state': 'Goa', 'address': 'Baga'}, follow_redirects=True)
    assert b'Palm Haven' in res_prop.data

    with app.app_context():
        hid = Hotel.query.filter_by(name='Palm Haven').first().id

    res_room = client.post('/hotels/rooms/create', data={'hotel_id': hid, 'room_name': 'Ocean Suite', 'price_per_night': 4500, 'capacity': 2, 'total_rooms': 5}, follow_redirects=True)
    assert b'Ocean Suite' in res_room.data


def test_public_hotels_filter(app, client):
    with app.app_context():
        p = User(name="PubHot", email="pubhot@test.com", role="hotel")
        p.set_password("pass")
        db.session.add(p)
        db.session.commit()
        h1 = Hotel(partner_id=p.id, name="Goa Stay", address="Beach", city="Goa", state="Goa", status="active")
        h2 = Hotel(partner_id=p.id, name="Jaipur Fort Stay", address="Old City", city="Jaipur", state="Rajasthan", status="active")
        db.session.add_all([h1, h2])
        db.session.commit()

    res = client.get('/hotels/?city=Goa')
    assert b'Goa Stay' in res.data
    assert b'Jaipur Fort Stay' not in res.data


def test_non_overlapping_hotel_reservations_allowed(app):
    with app.app_context():
        partner = User(name="NonOvPart", email="nonov@test.com", role="hotel")
        partner.set_password("pass")
        trav = User(name="NonOvTrav", email="nonovt@test.com", role="traveler")
        trav.set_password("pass")
        db.session.add_all([partner, trav])
        db.session.commit()

        hotel = Hotel(partner_id=partner.id, name="Back2Back", address="Rd", city="Goa", state="Goa")
        db.session.add(hotel)
        db.session.commit()
        room = RoomType(hotel_id=hotel.id, room_name="Standard", price_per_night=2000.0, capacity=2, total_rooms=1, available_rooms=1)
        db.session.add(room)
        db.session.commit()

        r1, err1 = AvailabilityService.book_hotel_room(trav.id, room.id, date.today() + timedelta(days=2), date.today() + timedelta(days=4), 1)
        r2, err2 = AvailabilityService.book_hotel_room(trav.id, room.id, date.today() + timedelta(days=4), date.today() + timedelta(days=6), 1)
        assert err1 is None and r1 is not None
        assert err2 is None and r2 is not None


def test_cancel_hotel_reservation_frees_room(app):
    with app.app_context():
        partner = User(name="CanPart", email="canpart@test.com", role="hotel")
        partner.set_password("pass")
        trav = User(name="CanTrav", email="cantrav@test.com", role="traveler")
        trav.set_password("pass")
        db.session.add_all([partner, trav])
        db.session.commit()
        hotel = Hotel(partner_id=partner.id, name="FreeRoom", address="Rd", city="Ooty", state="TN")
        db.session.add(hotel)
        db.session.commit()
        room = RoomType(hotel_id=hotel.id, room_name="Cottage", price_per_night=3000.0, capacity=2, total_rooms=1, available_rooms=1)
        db.session.add(room)
        db.session.commit()

        d1 = date.today() + timedelta(days=5)
        d2 = date.today() + timedelta(days=7)
        res1, _ = AvailabilityService.book_hotel_room(trav.id, room.id, d1, d2, 1)
        ok, err = AvailabilityService.cancel_hotel_reservation(res1.id, trav.id, "Change of plans")
        assert ok is True and err is None

        res2, err2 = AvailabilityService.book_hotel_room(trav.id, room.id, d1, d2, 1)
        assert err2 is None and res2 is not None


def test_http_hotel_reservation_cancel(app, client):
    with app.app_context():
        partner = User(name="HotCanP", email="hotcanp@example.com", role="hotel", status="active")
        partner.set_password("pass123")
        trav = User(name="HotCanT", email="hotcant@example.com", role="traveler", status="active")
        trav.set_password("pass123")
        db.session.add_all([partner, trav])
        db.session.commit()
        h = Hotel(partner_id=partner.id, name="Cancel Inn", address="Rd", city="Goa", state="Goa")
        db.session.add(h)
        db.session.commit()
        r = RoomType(hotel_id=h.id, room_name="Suite", price_per_night=4000.0, capacity=2, total_rooms=2, available_rooms=2)
        db.session.add(r)
        db.session.commit()
        resv, _ = AvailabilityService.book_hotel_room(trav.id, r.id, date.today() + timedelta(days=4), date.today() + timedelta(days=6), 1)
        rid = resv.id

    client.post('/auth/login', data={'email': 'hotcant@example.com', 'password': 'pass123'})
    res = client.post(f'/hotels/reservations/{rid}/cancel', data={'reason': 'Plans changed'}, follow_redirects=True)
    assert b'cancelled' in res.data.lower()


def test_hotels_api_list(app, client):
    with app.app_context():
        p = User(name="ApiHotP", email="apihotp@example.com", role="hotel")
        p.set_password("pass")
        db.session.add(p)
        db.session.commit()
        db.session.add(Hotel(partner_id=p.id, name="API Resort", address="Coast", city="Goa", state="Goa", status="active"))
        db.session.commit()

    res = client.get('/hotels/api/list')
    assert res.status_code == 200
    names = [h['name'] for h in res.get_json()]
    assert 'API Resort' in names
