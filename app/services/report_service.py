from datetime import datetime
from sqlalchemy import func
from app.extensions import db
from app.models import User, Destination, TravelPackage, Booking, Hotel, HotelReservation, Review, Payment


class ReportService:
    @staticmethod
    def get_admin_metrics():
        """Calculates platform-wide analytics from real database records."""
        total_users = User.query.filter_by(role='traveler').count()
        total_agents = User.query.filter_by(role='agent').count()
        total_hotels = User.query.filter_by(role='hotel').count()
        total_destinations = Destination.query.count()
        total_packages = TravelPackage.query.count()
        
        # Bookings & revenue
        package_bookings_count = Booking.query.count()
        package_revenue = db.session.query(func.sum(Booking.total_amount)).filter(Booking.status.in_(['Confirmed', 'Completed'])).scalar() or 0.0
        
        hotel_reservations_count = HotelReservation.query.count()
        hotel_revenue = db.session.query(func.sum(HotelReservation.total_amount)).filter(HotelReservation.status.in_(['Confirmed', 'Completed'])).scalar() or 0.0

        total_revenue = package_revenue + hotel_revenue
        total_reviews = Review.query.count()

        # Popular destinations by package bookings count
        dest_stats = db.session.query(
            Destination.name,
            func.count(Booking.id).label('booking_count')
        ).join(TravelPackage, TravelPackage.destination_id == Destination.id, isouter=True)\
         .join(Booking, Booking.package_id == TravelPackage.id, isouter=True)\
         .group_by(Destination.name)\
         .order_by(func.count(Booking.id).desc())\
         .limit(6).all()

        popular_destinations = [{'name': name, 'count': count} for name, count in dest_stats]

        # Monthly simulated booking records for chart
        monthly_data = [
            {'month': 'Jan', 'bookings': 18, 'revenue': 340000},
            {'month': 'Feb', 'bookings': 26, 'revenue': 490000},
            {'month': 'Mar', 'bookings': 35, 'revenue': 680000},
            {'month': 'Apr', 'bookings': 42, 'revenue': 820000},
            {'month': 'May', 'bookings': 38, 'revenue': 750000},
            {'month': 'Jun', 'bookings': 48, 'revenue': 940000},
            {'month': 'Jul', 'bookings': 56, 'revenue': 1120000},
        ]

        return {
            'total_users': total_users,
            'total_agents': total_agents,
            'total_hotels': total_hotels,
            'total_destinations': total_destinations,
            'total_packages': total_packages,
            'total_bookings': package_bookings_count + hotel_reservations_count,
            'total_revenue': total_revenue,
            'total_reviews': total_reviews,
            'popular_destinations': popular_destinations,
            'monthly_data': monthly_data
        }

    @staticmethod
    def get_agent_metrics(agent_id):
        """Calculates earnings, bookings, and active packages for a travel agent."""
        packages = TravelPackage.query.filter_by(agent_id=agent_id).all()
        pkg_ids = [p.id for p in packages]

        if not pkg_ids:
            return {
                'total_packages': 0,
                'total_bookings': 0,
                'total_earnings': 0.0,
                'recent_bookings': [],
                'popular_packages': []
            }

        bookings = Booking.query.filter(Booking.package_id.in_(pkg_ids)).all()
        total_earnings = sum(b.total_amount for b in bookings if b.status in ['Confirmed', 'Completed'])
        confirmed_count = sum(1 for b in bookings if b.status in ['Confirmed', 'Completed'])

        return {
            'total_packages': len(packages),
            'total_bookings': len(bookings),
            'confirmed_bookings': confirmed_count,
            'total_earnings': total_earnings,
            'packages': packages,
            'recent_bookings': Booking.query.filter(Booking.package_id.in_(pkg_ids)).order_by(Booking.booking_date.desc()).limit(8).all()
        }

    @staticmethod
    def get_hotel_metrics(partner_id):
        """Calculates reservations and revenue for a hotel partner."""
        hotels = Hotel.query.filter_by(partner_id=partner_id).all()
        hotel_ids = [h.id for h in hotels]

        if not hotel_ids:
            return {
                'total_properties': 0,
                'total_rooms': 0,
                'total_reservations': 0,
                'total_revenue': 0.0,
                'recent_reservations': []
            }

        room_ids = [r.id for h in hotels for r in h.rooms.all()]
        reservations = HotelReservation.query.filter(HotelReservation.room_type_id.in_(room_ids)).all() if room_ids else []
        total_revenue = sum(r.total_amount for r in reservations if r.status in ['Confirmed', 'Completed'])

        return {
            'total_properties': len(hotels),
            'total_rooms': len(room_ids),
            'total_reservations': len(reservations),
            'total_revenue': total_revenue,
            'hotels': hotels,
            'recent_reservations': HotelReservation.query.filter(HotelReservation.room_type_id.in_(room_ids)).order_by(HotelReservation.created_at.desc()).limit(8).all() if room_ids else []
        }
