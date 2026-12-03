from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Hotel, RoomType, HotelReservation
from app.utils.decorators import hotel_required
from app.services.availability_service import AvailabilityService
from app.services.report_service import ReportService

hotels_bp = Blueprint('hotels', __name__, url_prefix='/hotels')


@hotels_bp.route('/')
def list_hotels():
    city = request.args.get('city', '').strip()
    search = request.args.get('q', '').strip()
    max_price = request.args.get('max_price', '').strip()

    query = Hotel.query.filter_by(status='active')
    if city:
        query = query.filter(Hotel.city.ilike(f'%{city}%'))
    if search:
        query = query.filter(
            (Hotel.name.ilike(f'%{search}%')) |
            (Hotel.city.ilike(f'%{search}%')) |
            (Hotel.state.ilike(f'%{search}%'))
        )

    hotels = query.all()
    if max_price and max_price.isdigit():
        cap = float(max_price)
        hotels = [h for h in hotels if h.min_price <= cap]
    cities = db.session.query(Hotel.city).distinct().all()
    cities = [c[0] for c in cities if c[0]]

    return render_template(
        'hotels/properties.html',
        hotels=hotels,
        cities=cities,
        selected_city=city,
        search_query=search,
        max_price=max_price,
        is_public_view=True
    )


@hotels_bp.route('/<int:hotel_id>')
def details(hotel_id):
    hotel = db.get_or_404(Hotel, hotel_id)
    rooms = hotel.rooms.all()
    reviews = hotel.reviews.all()
    return render_template('hotels/rooms.html', hotel=hotel, rooms=rooms, reviews=reviews, is_public_view=True)


@hotels_bp.route('/rooms/<int:room_id>/book', methods=['GET', 'POST'])
@login_required
def book_room(room_id):
    room = db.get_or_404(RoomType, room_id)

    if request.method == 'POST':
        check_in_str = request.form.get('check_in')
        check_out_str = request.form.get('check_out')
        rooms_count = int(request.form.get('rooms_count', 1))
        guests_count = int(request.form.get('guests_count', 2))
        payment_method = request.form.get('payment_method', 'Card')
        special_requests = request.form.get('special_requests', '').strip()

        try:
            check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
            check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please select valid check-in and check-out dates.', 'danger')
            return render_template('hotels/availability.html', room=room)

        reservation, err = AvailabilityService.book_hotel_room(
            traveler_id=current_user.id,
            room_type_id=room.id,
            check_in=check_in,
            check_out=check_out,
            rooms_count=rooms_count,
            guests_count=guests_count,
            payment_method=payment_method,
            special_requests=special_requests
        )

        if err:
            flash(err, 'danger')
            return render_template('hotels/availability.html', room=room)

        flash('Hotel reservation confirmed successfully!', 'success')
        return redirect(url_for('traveler.hotel_reservations'))

    return render_template('hotels/availability.html', room=room)


# Partner Dashboard & Operations
@hotels_bp.route('/dashboard')
@login_required
@hotel_required
def dashboard():
    metrics = ReportService.get_hotel_metrics(current_user.id)
    return render_template('hotels/dashboard.html', metrics=metrics)


@hotels_bp.route('/properties')
@login_required
@hotel_required
def manage_properties():
    partner_hotels = Hotel.query.filter_by(partner_id=current_user.id).all()
    return render_template('hotels/properties.html', hotels=partner_hotels, is_public_view=False)


@hotels_bp.route('/properties/create', methods=['POST'])
@login_required
@hotel_required
def create_property():
    name = request.form.get('name', '').strip()
    address = request.form.get('address', '').strip()
    city = request.form.get('city', '').strip()
    state = request.form.get('state', '').strip()
    description = request.form.get('description', '').strip()
    amenities = request.form.get('amenities', '').strip()
    image = request.form.get('image', '').strip()

    if not name or not city:
        flash('Property name and city are required.', 'danger')
        return redirect(url_for('hotels.manage_properties'))

    hotel = Hotel(
        partner_id=current_user.id,
        name=name,
        address=address,
        city=city,
        state=state,
        description=description,
        amenities=amenities or 'WiFi, Swimming Pool, Free Breakfast, AC Rooms',
        image=image or 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&auto=format&fit=crop&q=80',
        status='active'
    )
    db.session.add(hotel)
    db.session.commit()
    flash(f'Property "{hotel.name}" added successfully!', 'success')
    return redirect(url_for('hotels.manage_properties'))


@hotels_bp.route('/rooms')
@login_required
@hotel_required
def manage_rooms():
    partner_hotels = Hotel.query.filter_by(partner_id=current_user.id).all()
    hotel_ids = [h.id for h in partner_hotels]
    rooms = RoomType.query.filter(RoomType.hotel_id.in_(hotel_ids)).all() if hotel_ids else []
    return render_template('hotels/rooms.html', rooms=rooms, hotels=partner_hotels, is_public_view=False)


@hotels_bp.route('/rooms/create', methods=['POST'])
@login_required
@hotel_required
def create_room():
    hotel_id = int(request.form.get('hotel_id'))
    room_name = request.form.get('room_name', '').strip()
    price = float(request.form.get('price_per_night', 2500.0))
    capacity = int(request.form.get('capacity', 2))
    total_rooms = int(request.form.get('total_rooms', 10))
    amenities = request.form.get('amenities', 'King Bed, Mountain View, WiFi, Bath')
    description = request.form.get('description', '').strip()

    room = RoomType(
        hotel_id=hotel_id,
        room_name=room_name,
        price_per_night=price,
        capacity=capacity,
        total_rooms=total_rooms,
        available_rooms=total_rooms,
        amenities=amenities,
        description=description,
        image='https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800&auto=format&fit=crop&q=80'
    )
    db.session.add(room)
    db.session.commit()
    flash('New room category created successfully!', 'success')
    return redirect(url_for('hotels.manage_rooms'))


@hotels_bp.route('/reservations')
@login_required
@hotel_required
def reservations():
    partner_hotels = Hotel.query.filter_by(partner_id=current_user.id).all()
    hotel_ids = [h.id for h in partner_hotels]
    room_ids = [r.id for r in RoomType.query.filter(RoomType.hotel_id.in_(hotel_ids)).all()] if hotel_ids else []
    reservations_list = HotelReservation.query.filter(HotelReservation.room_type_id.in_(room_ids)).order_by(HotelReservation.created_at.desc()).all() if room_ids else []
    return render_template('hotels/reservations.html', reservations=reservations_list)


@hotels_bp.route('/customers')
@login_required
@hotel_required
def customers():
    partner_hotels = Hotel.query.filter_by(partner_id=current_user.id).all()
    hotel_ids = [h.id for h in partner_hotels]
    room_ids = [r.id for r in RoomType.query.filter(RoomType.hotel_id.in_(hotel_ids)).all()] if hotel_ids else []
    reservations_list = HotelReservation.query.filter(HotelReservation.room_type_id.in_(room_ids)).all() if room_ids else []
    guests = {r.traveler_id: r.traveler for r in reservations_list}.values()
    return render_template('hotels/customers.html', guests=list(guests))


@hotels_bp.route('/reports')
@login_required
@hotel_required
def reports():
    metrics = ReportService.get_hotel_metrics(current_user.id)
    return render_template('hotels/reports.html', metrics=metrics)


@hotels_bp.route('/settings', methods=['GET', 'POST'])
@login_required
@hotel_required
def settings():
    if request.method == 'POST':
        company = request.form.get('company_name', '').strip()
        phone = request.form.get('phone', '').strip()
        if company:
            current_user.company_name = company
        current_user.phone = phone
        db.session.commit()
        flash('Hotel partner settings updated!', 'success')
        return redirect(url_for('hotels.settings'))
    return render_template('hotels/settings.html')


@hotels_bp.route('/reservations/<int:reservation_id>/cancel', methods=['POST'])
@login_required
def cancel_reservation(reservation_id):
    reason = request.form.get('reason', 'Traveler cancelled reservation').strip()
    ok, err = AvailabilityService.cancel_hotel_reservation(reservation_id, current_user.id, reason)
    if err:
        flash(err, 'danger')
    else:
        flash('Hotel reservation cancelled and refund initiated.', 'info')
    return redirect(url_for('traveler.hotel_reservations'))


@hotels_bp.route('/reservations/<int:reservation_id>/status', methods=['POST'])
@login_required
@hotel_required
def update_reservation_status(reservation_id):
    res = db.get_or_404(HotelReservation, reservation_id)
    if res.room_type.hotel.partner_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('hotels.reservations'))
    new_status = request.form.get('status')
    if new_status in ['Confirmed', 'Completed', 'Cancelled']:
        res.status = new_status
        db.session.commit()
        flash(f'Reservation {res.reservation_reference} marked as {new_status}.', 'success')
    return redirect(url_for('hotels.reservations'))


@hotels_bp.route('/api/list')
def api_list():
    """Return active hotels as JSON."""
    items = Hotel.query.filter_by(status='active').order_by(Hotel.name).all()
    return jsonify([{
        'id': h.id,
        'name': h.name,
        'city': h.city,
        'state': h.state,
        'rating': h.rating,
        'min_price': h.min_price
    } for h in items])
