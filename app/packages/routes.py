from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import TravelPackage, Destination, Review
from app.services.booking_service import BookingService
from app.utils.helpers import safe_int

packages_bp = Blueprint('packages', __name__, url_prefix='/packages')


@packages_bp.route('/')
def list_packages():
    """Render filtered list of active travel packages."""
    search = request.args.get('q', '').strip()
    dest_id = request.args.get('destination')
    max_price = request.args.get('max_price')
    sort_by = request.args.get('sort', 'newest')

    query = TravelPackage.query.filter_by(is_active=True)

    if dest_id and dest_id.isdigit():
        query = query.filter_by(destination_id=int(dest_id))

    if search:
        query = query.filter(
            (TravelPackage.title.ilike(f'%{search}%')) |
            (TravelPackage.description.ilike(f'%{search}%'))
        )

    if max_price and max_price.isdigit():
        query = query.filter(TravelPackage.price <= float(max_price))

    if sort_by == 'price_asc':
        query = query.order_by(TravelPackage.price.asc())
    elif sort_by == 'price_desc':
        query = query.order_by(TravelPackage.price.desc())
    elif sort_by == 'duration':
        query = query.order_by(TravelPackage.duration_days.asc())
    packages = query.all()
    destinations = Destination.query.all()

    return render_template(
        'packages/list.html',
        packages=packages,
        destinations=destinations,
        selected_destination=safe_int(dest_id),
        search_query=search,
        max_price=max_price,
        sort_by=sort_by
    )


@packages_bp.route('/<int:package_id>')
def details(package_id):
    package = db.get_or_404(TravelPackage, package_id)
    reviews = package.reviews.order_by(Review.created_at.desc()).all()
    inclusions = package.inclusions.filter_by(type='inclusion').all()
    exclusions = package.inclusions.filter_by(type='exclusion').all()

    return render_template(
        'packages/details.html',
        package=package,
        reviews=reviews,
        inclusions=inclusions,
        exclusions=exclusions
    )


@packages_bp.route('/<int:package_id>/book', methods=['GET', 'POST'])
@login_required
def booking_form(package_id):
    package = db.get_or_404(TravelPackage, package_id)

    if not package.is_available:
        flash('This travel package is currently sold out or inactive.', 'warning')
        return redirect(url_for('packages.details', package_id=package_id))

    if request.method == 'POST':
        travel_date_str = request.form.get('travel_date')
        try:
            travelers_count = max(int(request.form.get('travelers_count', 1)), 1)
        except (ValueError, TypeError):
            flash('Invalid number of travelers.', 'danger')
            return render_template('packages/booking_form.html', package=package)
        payment_method = request.form.get('payment_method', 'Card')
        special_requests = request.form.get('special_requests', '').strip()

        try:
            travel_date = datetime.strptime(travel_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please select a valid future travel date.', 'danger')
            return render_template('packages/booking_form.html', package=package)

        # Collect traveler names and ages
        travelers_data = []
        for i in range(travelers_count):
            name = request.form.get(f'traveler_name_{i}', '').strip() or f"Traveler {i+1}"
            age = request.form.get(f'traveler_age_{i}', 25)
            gender = request.form.get(f'traveler_gender_{i}', 'Not Specified')
            phone = request.form.get(f'traveler_phone_{i}', '')
            travelers_data.append({
                'name': name,
                'age': age,
                'gender': gender,
                'phone': phone
            })

        booking, err = BookingService.create_package_booking(
            traveler_id=current_user.id,
            package_id=package.id,
            travel_date=travel_date,
            travelers_data=travelers_data,
            payment_method=payment_method,
            special_requests=special_requests
        )

        if err:
            flash(err, 'danger')
            return render_template('packages/booking_form.html', package=package)

        flash('Your holiday package has been booked and confirmed successfully!', 'success')
        return redirect(url_for('bookings.confirmation', booking_id=booking.id))

    return render_template('packages/booking_form.html', package=package)


@packages_bp.route('/api/list')
def api_list():
    """Return active travel packages as JSON."""
    pkgs = TravelPackage.query.filter_by(is_active=True).all()
    return jsonify([{
        'id': p.id,
        'title': p.title,
        'destination': p.destination.name if p.destination else None,
        'duration': p.duration_display,
        'price': p.price,
        'remaining_capacity': p.remaining_capacity
    } for p in pkgs])


@packages_bp.route('/api/<int:package_id>')
def api_detail(package_id):
    """Return single package details as JSON."""
    pkg = db.get_or_404(TravelPackage, package_id)
    return jsonify({
        'id': pkg.id,
        'title': pkg.title,
        'destination': pkg.destination.name if pkg.destination else None,
        'duration': pkg.duration_display,
        'price': pkg.price,
        'capacity': pkg.capacity,
        'remaining_capacity': pkg.remaining_capacity,
        'is_active': pkg.is_active
    })
