from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Destination, TravelPackage, Hotel, RoomType, Review
from app.services.booking_service import BookingService
from app.services.availability_service import AvailabilityService
from app.services.itinerary_service import ItineraryService
from app.services.budget_service import BudgetService
from app.services.report_service import ReportService


def test_end_to_end_travel_ecosystem_lifecycle():
    """Verify full multi-role workflow across packages, hotels, trips, budgets, and reports."""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        try:
            agent = User(name='E2E Agent', email='e2e_agent@test.com', role='agent', status='active')
            agent.set_password('pass123')
            hotelier = User(name='E2E Hotelier', email='e2e_hotel@test.com', role='hotel', status='active')
            hotelier.set_password('pass123')
            traveler = User(name='E2E Traveler', email='e2e_trav@test.com', role='traveler', status='active')
            traveler.set_password('pass123')
            dest = Destination(name='Munnar', state='Kerala', category='Hill Station', description='Tea estates', is_popular=True)
            db.session.add_all([agent, hotelier, traveler, dest])
            db.session.commit()

            pkg = TravelPackage(
                agent_id=agent.id,
                destination_id=dest.id,
                title='Munnar Misty Escape',
                price=12000.0,
                capacity=4,
                remaining_capacity=4,
            )
            hotel = Hotel(partner_id=hotelier.id, name='Tea Valley Inn', address='Hill Rd', city='Munnar', state='Kerala')
            db.session.add_all([pkg, hotel])
            db.session.commit()

            room = RoomType(hotel_id=hotel.id, room_name='Valley View', price_per_night=4000.0, capacity=2, total_rooms=2, available_rooms=2)
            db.session.add(room)
            db.session.commit()

            booking, b_err = BookingService.create_package_booking(
                traveler.id,
                pkg.id,
                date.today() + timedelta(days=10),
                [{'name': 'E2E Traveler', 'age': 28, 'gender': 'Female'}],
            )
            assert b_err is None and booking.total_amount == 12000.0
            assert pkg.remaining_capacity == 3

            res, r_err = AvailabilityService.book_hotel_room(
                traveler.id,
                room.id,
                date.today() + timedelta(days=10),
                date.today() + timedelta(days=12),
                rooms_count=1,
            )
            assert r_err is None and res.total_amount == 8000.0

            trip, t_err = ItineraryService.create_trip(
                traveler.id,
                'Munnar Autumn Retreat',
                dest.id,
                date.today() + timedelta(days=10),
                date.today() + timedelta(days=12),
                estimated_budget=25000.0,
            )
            assert t_err is None
            act, _ = ItineraryService.add_activity(trip.id, 1, 'Tea Museum Walk')
            assert act is not None

            exp, e_err = BudgetService.add_expense(trip.id, 'Food', 1800.0, 'Local cuisine', date.today())
            assert e_err is None and exp.amount == 1800.0
            summary = BudgetService.get_trip_budget_summary(trip.id)
            assert summary['remaining_budget'] == 23200.0

            db.session.add(Review(traveler_id=traveler.id, destination_id=dest.id, rating=5, comment='Scenic hills', is_verified=True))
            db.session.commit()

            admin_metrics = ReportService.get_admin_metrics()
            assert admin_metrics['total_revenue'] == 20000.0
            assert ReportService.get_agent_metrics(agent.id)['total_earnings'] == 12000.0
            assert ReportService.get_hotel_metrics(hotelier.id)['total_revenue'] == 8000.0
        finally:
            db.session.remove()
            db.drop_all()


def test_end_to_end_cancellations_restore_inventory():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        try:
            agent = User(name='CanAgent', email='can_e2e_ag@test.com', role='agent', status='active')
            agent.set_password('pass123')
            hotelier = User(name='CanHot', email='can_e2e_hot@test.com', role='hotel', status='active')
            hotelier.set_password('pass123')
            traveler = User(name='CanTrav', email='can_e2e_tr@test.com', role='traveler', status='active')
            traveler.set_password('pass123')
            dest = Destination(name='Alleppey', state='Kerala', category='Nature', description='Backwaters')
            db.session.add_all([agent, hotelier, traveler, dest])
            db.session.commit()

            pkg = TravelPackage(agent_id=agent.id, destination_id=dest.id, title='Houseboat Stay', price=8000.0, capacity=2, remaining_capacity=2)
            hotel = Hotel(partner_id=hotelier.id, name='Lagoon Villa', address='Canal Rd', city='Alleppey', state='Kerala')
            db.session.add_all([pkg, hotel])
            db.session.commit()

            room = RoomType(hotel_id=hotel.id, room_name='Deck Suite', price_per_night=3000.0, capacity=2, total_rooms=1, available_rooms=1)
            db.session.add(room)
            db.session.commit()

            booking, _ = BookingService.create_package_booking(
                traveler.id, pkg.id, date.today() + timedelta(days=7), [{'name': 'A', 'age': 26}, {'name': 'B', 'age': 27}]
            )
            assert pkg.remaining_capacity == 0
            ok_b, _ = BookingService.cancel_booking(booking.id, traveler.id, 'Rescheduled')
            assert ok_b is True and pkg.remaining_capacity == 2

            cin = date.today() + timedelta(days=7)
            cout = date.today() + timedelta(days=9)
            res, _ = AvailabilityService.book_hotel_room(traveler.id, room.id, cin, cout, rooms_count=1)
            assert AvailabilityService.is_room_available(room.id, cin, cout, 1)[0] is False
            ok_h, _ = AvailabilityService.cancel_hotel_reservation(res.id, traveler.id, 'Plan changed')
            assert ok_h is True and AvailabilityService.is_room_available(room.id, cin, cout, 1)[0] is True
        finally:
            db.session.remove()
            db.drop_all()
