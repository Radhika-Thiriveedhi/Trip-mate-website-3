from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import TransportOption, TransportBooking

transportation_bp = Blueprint('transportation', __name__, url_prefix='/transportation')


@transportation_bp.route('/')
def list_options():
    source = request.args.get('source', '').strip()
    destination = request.args.get('destination', '').strip()
    transport_type = request.args.get('type', '').strip()

    query = TransportOption.query.filter_by(is_active=True)
    if source:
        query = query.filter(TransportOption.source.ilike(f'%{source}%'))
    if destination:
        query = query.filter(TransportOption.destination.ilike(f'%{destination}%'))
    if transport_type and transport_type != 'All':
        query = query.filter_by(type=transport_type)

    options = query.all()
    types = ['All', 'Cab', 'Bus', 'Train', 'Flight']

    return render_template(
        'transportation/list.html',
        options=options,
        types=types,
        selected_type=transport_type or 'All',
        source=source,
        destination=destination
    )


@transportation_bp.route('/<int:transport_id>')
def details(transport_id):
    option = db.get_or_404(TransportOption, transport_id)
    user_bookings = TransportBooking.query.filter_by(traveler_id=current_user.id, transport_id=option.id).all() if current_user.is_authenticated else []
    return render_template('transportation/details.html', option=option, user_bookings=user_bookings)


@transportation_bp.route('/<int:transport_id>/book', methods=['GET', 'POST'])
@login_required
def booking(transport_id):
    option = db.get_or_404(TransportOption, transport_id)

    if request.method == 'POST':
        travel_date_str = request.form.get('travel_date')
        try:
            passengers = int(request.form.get('passengers', 1))
            if passengers <= 0:
                raise ValueError
        except (ValueError, TypeError):
            flash('Passenger count must be at least 1.', 'danger')
            return render_template('transportation/booking.html', option=option)

        try:
            travel_date = datetime.strptime(travel_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please select a valid future travel date.', 'danger')
            return render_template('transportation/booking.html', option=option)

        if travel_date < date.today():
            flash('Travel date cannot be in the past.', 'danger')
            return render_template('transportation/booking.html', option=option)

        if option.remaining_seats < passengers:
            flash(f'Only {option.remaining_seats} seats remaining on this schedule.', 'danger')
            return render_template('transportation/booking.html', option=option)

        total_price = option.price * passengers
        option.remaining_seats -= passengers

        booking_record = TransportBooking(
            traveler_id=current_user.id,
            transport_id=option.id,
            travel_date=travel_date,
            passengers=passengers,
            total_price=total_price,
            status='Confirmed'
        )
        db.session.add(booking_record)
        db.session.commit()

        flash('Transport booking confirmed successfully!', 'success')
        return redirect(url_for('transportation.details', transport_id=option.id))

    return render_template('transportation/booking.html', option=option)


@transportation_bp.route('/api/list')
def api_list():
    """Return active transportation options as JSON."""
    items = TransportOption.query.filter_by(is_active=True).all()
    return jsonify([{
        'id': o.id,
        'provider_name': o.provider_name,
        'type': o.type,
        'source': o.source,
        'destination': o.destination,
        'price': o.price,
        'remaining_seats': o.remaining_seats
    } for o in items])
