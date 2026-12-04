from datetime import date
from app.extensions import db
from app.models import HotelReservation, RoomType, Payment, Cancellation
from app.services.notification_service import create_notification


class AvailabilityService:
    @staticmethod
    def is_room_available(room_type_id, check_in, check_out, requested_rooms=1):
        """
        Checks if the room type has sufficient inventory for the requested date window.
        A room cannot be booked if overlapping confirmed reservations consume all inventory.
        """
        room = db.session.get(RoomType, room_type_id)
        if not room:
            return False, "Room type not found."

        # Overlapping reservations are where:
        # existing.check_in < requested.check_out AND existing.check_out > requested.check_in
        overlapping_count = db.session.query(db.func.sum(HotelReservation.rooms_count)).filter(
            HotelReservation.room_type_id == room_type_id,
            HotelReservation.status.in_(['Pending', 'Confirmed']),
            HotelReservation.check_in < check_out,
            HotelReservation.check_out > check_in
        ).scalar() or 0

        available = room.total_rooms - overlapping_count
        if available < requested_rooms:
            return False, f"Only {max(available, 0)} room(s) available for selected dates."

        return True, None

    @staticmethod
    def book_hotel_room(traveler_id, room_type_id, check_in, check_out, rooms_count=1, guests_count=2, payment_method='Card', special_requests=None):
        """
        Validates overlap and reserves hotel room with server-side price calculation.
        """
        room = db.session.get(RoomType, room_type_id)
        if not room:
            return None, "Room type does not exist."

        if check_in < date.today():
            return None, "Check-in date cannot be in the past."

        if check_out <= check_in:
            return None, "Check-out date must be after check-in date."

        if int(rooms_count) <= 0:
            return None, "At least one room must be requested."

        is_avail, err = AvailabilityService.is_room_available(room_type_id, check_in, check_out, rooms_count)
        if not is_avail:
            return None, err

        nights = (check_out - check_in).days
        nightly_rate = room.price_per_night
        total_amount = nightly_rate * nights * rooms_count

        reservation = HotelReservation(
            traveler_id=traveler_id,
            room_type_id=room_type_id,
            check_in=check_in,
            check_out=check_out,
            rooms_count=rooms_count,
            guests_count=guests_count,
            nightly_rate=nightly_rate,
            total_amount=total_amount,
            status='Confirmed',
            special_requests=special_requests
        )
        db.session.add(reservation)
        db.session.flush()

        # Simulated payment
        payment = Payment(
            hotel_reservation_id=reservation.id,
            amount=total_amount,
            method=payment_method,
            status='Completed'
        )
        db.session.add(payment)

        # Notify
        create_notification(
            user_id=traveler_id,
            title="Hotel Reservation Confirmed",
            message=f"Stay at {room.hotel.name} ({room.room_name}) from {check_in.strftime('%d %b')} to {check_out.strftime('%d %b')} confirmed.",
            category="success",
            link="/traveler/hotels"
        )
        create_notification(
            user_id=room.hotel.partner_id,
            title="New Hotel Reservation",
            message=f"Reservation {reservation.reservation_reference} confirmed for {room.room_name} ({rooms_count} rooms).",
            category="booking",
            link="/hotels/reservations"
        )

        db.session.commit()
        return reservation, None

    @staticmethod
    def cancel_hotel_reservation(reservation_id, traveler_id, reason):
        """Cancel a traveler hotel reservation, approve 90% refund, and notify traveler."""
        res = db.session.get(HotelReservation, reservation_id)
        if not res or res.traveler_id != traveler_id:
            return False, "Reservation not found or unauthorized."

        if res.status not in ['Pending', 'Confirmed']:
            return False, f"Reservation is already {res.status}."

        res.status = 'Cancelled'
        cancellation = Cancellation(
            hotel_reservation_id=res.id,
            reason=reason or "Traveler cancelled reservation",
            refund_amount=res.total_amount * 0.90,
            status='Approved'
        )
        db.session.add(cancellation)
        for p in res.payments:
            p.status = 'Refunded'

        create_notification(
            user_id=traveler_id,
            title="Hotel Stay Cancelled",
            message=f"Reservation {res.reservation_reference} has been cancelled with refund of ₹{cancellation.refund_amount:,.0f}.",
            category="warning",
            link="/traveler/hotels"
        )
        db.session.commit()
        return True, None
