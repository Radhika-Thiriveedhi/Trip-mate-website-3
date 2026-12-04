from datetime import datetime, date
from app.extensions import db
from app.models import Booking, BookingTraveler, Payment, Cancellation, TravelPackage, Notification
from app.services.notification_service import create_notification


class BookingService:
    @staticmethod
    def create_package_booking(traveler_id, package_id, travel_date, travelers_data, payment_method='Card', special_requests=None):
        """
        Creates a package booking with server-side capacity check and price calculation.
        travelers_data is a list of dicts: [{'name': '...', 'age': 28, 'gender': 'Male', 'phone': '...'}]
        """
        package = db.session.get(TravelPackage, package_id)
        if not package or not package.is_active:
            return None, "Selected travel package is unavailable."

        if travel_date and travel_date < date.today():
            return None, "Travel date cannot be in the past."

        count = len(travelers_data)
        if count <= 0:
            return None, "At least one traveler is required."

        if package.remaining_capacity < count:
            return None, f"Insufficient spots. Only {package.remaining_capacity} spots remain for this package."

        # Server-side pricing calculation guarantees totals match authoritative package price
        unit_price = package.price
        total_amount = unit_price * count

        # Deduct capacity
        package.remaining_capacity -= count

        # Create booking
        booking = Booking(
            traveler_id=traveler_id,
            package_id=package.id,
            travel_date=travel_date,
            travelers_count=count,
            unit_price=unit_price,
            total_amount=total_amount,
            status='Confirmed',  # Automatic confirmation upon valid checkout
            special_requests=special_requests
        )
        db.session.add(booking)
        db.session.flush()

        # Add traveler details
        for t in travelers_data:
            traveler_entry = BookingTraveler(
                booking_id=booking.id,
                traveler_name=t.get('name', 'Guest'),
                age=max(min(int(t.get('age', 25) or 25), 115), 1),
                gender=t.get('gender', 'Not Specified'),
                contact_number=t.get('phone', '')
            )
            db.session.add(traveler_entry)

        # Record simulated payment
        payment = Payment(
            booking_id=booking.id,
            amount=total_amount,
            method=payment_method,
            status='Completed'
        )
        db.session.add(payment)

        # Notify traveler and travel agent
        create_notification(
            user_id=traveler_id,
            title="Booking Confirmed!",
            message=f"Your trip booking for '{package.title}' ({booking.booking_reference}) has been confirmed.",
            category="success",
            link=f"/bookings/{booking.id}"
        )
        create_notification(
            user_id=package.agent_id,
            title="New Booking Received",
            message=f"New booking received for '{package.title}' by traveler ({count} guest{'s' if count>1 else ''}).",
            category="booking",
            link="/agents/bookings"
        )

        db.session.commit()
        return booking, None

    @staticmethod
    def cancel_booking(booking_id, user_id, reason):
        """
        Cancels a booking, updates cancellation record, and restores package capacity.
        """
        booking = db.session.get(Booking, booking_id)
        if not booking:
            return False, "Booking not found."

        if booking.traveler_id != user_id:
            return False, "Unauthorized cancellation attempt."

        if booking.status not in ['Pending', 'Confirmed']:
            return False, f"Booking cannot be cancelled because it is {booking.status}."

        # Restore package capacity
        if booking.package:
            booking.package.remaining_capacity += booking.travelers_count

        booking.status = 'Cancelled'

        # Record cancellation and simulated refund
        cancellation = Cancellation(
            booking_id=booking.id,
            reason=reason or "Traveler requested cancellation",
            refund_amount=booking.total_amount * 0.90,  # 90% refund policy
            status='Approved'
        )
        db.session.add(cancellation)

        # Update payment status
        for p in booking.payments:
            p.status = 'Refunded'

        # Notify
        create_notification(
            user_id=booking.traveler_id,
            title="Booking Cancelled",
            message=f"Your booking {booking.booking_reference} has been cancelled. Refund of ₹{cancellation.refund_amount:,.0f} approved.",
            category="warning",
            link=f"/bookings/{booking.id}"
        )
        create_notification(
            user_id=booking.package.agent_id,
            title="Booking Cancelled",
            message=f"Booking {booking.booking_reference} for '{booking.package.title}' was cancelled by customer.",
            category="warning",
            link="/agents/bookings"
        )

        db.session.commit()
        return True, None
