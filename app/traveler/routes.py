from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Trip, Booking, Favorite, HotelReservation, Review, TransportBooking
from app.utils.decorators import traveler_required
from app.utils.file_upload import save_uploaded_file

traveler_bp = Blueprint('traveler', __name__, url_prefix='/traveler')


@traveler_bp.route('/dashboard')
@login_required
@traveler_required
def dashboard():
    trips = Trip.query.filter_by(traveler_id=current_user.id).order_by(Trip.start_date.desc()).all()
    bookings = Booking.query.filter_by(traveler_id=current_user.id).order_by(Booking.booking_date.desc()).limit(5).all()
    hotel_res = HotelReservation.query.filter_by(traveler_id=current_user.id).order_by(HotelReservation.check_in.desc()).limit(5).all()
    favorites = Favorite.query.filter_by(traveler_id=current_user.id).limit(6).all()
    
    total_spent = sum(b.total_amount for b in bookings if b.status in ['Confirmed', 'Completed']) + \
                  sum(h.total_amount for h in hotel_res if h.status in ['Confirmed', 'Completed'])

    return render_template(
        'traveler/dashboard.html',
        trips=trips,
        bookings=bookings,
        hotel_res=hotel_res,
        favorites=favorites,
        total_spent=total_spent
    )


@traveler_bp.route('/trips')
@login_required
@traveler_required
def my_trips():
    trips = Trip.query.filter_by(traveler_id=current_user.id).order_by(Trip.start_date.desc()).all()
    return render_template('traveler/my_trips.html', trips=trips)


@traveler_bp.route('/saved')
@login_required
@traveler_required
def saved_destinations():
    favorites = Favorite.query.filter_by(traveler_id=current_user.id).all()
    return render_template('traveler/saved_destinations.html', favorites=favorites)


@traveler_bp.route('/hotels')
@login_required
@traveler_required
def hotel_reservations():
    reservations = HotelReservation.query.filter_by(traveler_id=current_user.id).order_by(HotelReservation.check_in.desc()).all()
    return render_template('traveler/hotels.html', reservations=reservations)


@traveler_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        bio = request.form.get('bio', '').strip()
        preferences = request.form.get('preferences', '').strip()

        if name:
            current_user.name = name
        current_user.phone = phone
        current_user.bio = bio
        current_user.travel_preferences = preferences

        avatar_file = request.files.get('avatar')
        if avatar_file and avatar_file.filename != '':
            saved_path = save_uploaded_file(avatar_file, subfolder='profiles')
            if saved_path:
                current_user.avatar = saved_path

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('traveler.profile'))

    return render_template('traveler/profile.html')


@traveler_bp.route('/settings')
@login_required
def settings():
    return render_template('traveler/settings.html')


@traveler_bp.route('/transport')
@login_required
@traveler_required
def transport_bookings():
    bookings = TransportBooking.query.filter_by(traveler_id=current_user.id).order_by(TransportBooking.created_at.desc()).all()
    return render_template('traveler/transport.html', bookings=bookings)


@traveler_bp.route('/reviews')
@login_required
@traveler_required
def my_reviews():
    reviews = Review.query.filter_by(traveler_id=current_user.id).order_by(Review.created_at.desc()).all()
    return render_template('traveler/reviews.html', reviews=reviews)


@traveler_bp.route('/api/summary')
@login_required
@traveler_required
def api_summary():
    """Return JSON summary counts for authenticated traveler."""
    return jsonify({
        'trips': Trip.query.filter_by(traveler_id=current_user.id).count(),
        'bookings': Booking.query.filter_by(traveler_id=current_user.id).count(),
        'hotel_reservations': HotelReservation.query.filter_by(traveler_id=current_user.id).count(),
        'favorites': Favorite.query.filter_by(traveler_id=current_user.id).count(),
    })
