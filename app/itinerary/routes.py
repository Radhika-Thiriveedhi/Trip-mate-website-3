from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Trip, Destination, Itinerary
from app.services.itinerary_service import ItineraryService
from app.utils.decorators import traveler_required

itinerary_bp = Blueprint('itinerary', __name__, url_prefix='/itinerary')


@itinerary_bp.route('/')
@login_required
def list_trips():
    trips = Trip.query.filter_by(traveler_id=current_user.id).order_by(Trip.start_date.desc()).all()
    return render_template('itinerary/list.html', trips=trips)


@itinerary_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new personal trip plan and initial budget."""
    destinations = Destination.query.order_by(Destination.name).all()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        destination_id = request.form.get('destination_id')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        budget = request.form.get('estimated_budget', 25000.0)
        notes = request.form.get('notes', '').strip()

        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please enter valid dates for your trip.', 'danger')
            return render_template('itinerary/create.html', destinations=destinations)

        dest_id = int(destination_id) if destination_id and destination_id.isdigit() else None

        trip, err = ItineraryService.create_trip(
            traveler_id=current_user.id,
            title=title,
            destination_id=dest_id,
            start_date=start_date,
            end_date=end_date,
            estimated_budget=budget,
            notes=notes
        )

        if err:
            flash(err, 'danger')
            return render_template('itinerary/create.html', destinations=destinations)

        flash('Your new trip planner and itinerary has been created!', 'success')
        return redirect(url_for('itinerary.details', trip_id=trip.id))

    return render_template('itinerary/create.html', destinations=destinations)


@itinerary_bp.route('/<int:trip_id>')
@login_required
def details(trip_id):
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access to this itinerary.', 'danger')
        return redirect(url_for('itinerary.list_trips'))

    # Group activities by day
    days_data = {}
    for d in range(1, trip.duration_days + 1):
        days_data[d] = []

    for item in trip.itineraries:
        if item.day_number not in days_data:
            days_data[item.day_number] = []
        days_data[item.day_number].append(item)

    return render_template('itinerary/details.html', trip=trip, days_data=days_data)


@itinerary_bp.route('/<int:trip_id>/activity/add', methods=['POST'])
@login_required
def add_activity(trip_id):
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('itinerary.list_trips'))

    day_number = request.form.get('day_number', 1)
    activity = request.form.get('activity', '').strip()
    location = request.form.get('location', '').strip()
    start_time = request.form.get('start_time', '09:00 AM').strip()
    notes = request.form.get('notes', '').strip()

    if not activity:
        flash('Activity description is required.', 'warning')
        return redirect(url_for('itinerary.details', trip_id=trip.id))

    item, err = ItineraryService.add_activity(
        trip_id=trip.id,
        day_number=day_number,
        activity=activity,
        location=location,
        start_time=start_time,
        notes=notes
    )

    if err:
        flash(err, 'danger')
    else:
        flash('Activity added to day itinerary!', 'success')

    return redirect(url_for('itinerary.details', trip_id=trip.id))


@itinerary_bp.route('/activity/<int:item_id>/toggle', methods=['POST'])
@login_required
def toggle_activity(item_id):
    success, state = ItineraryService.toggle_activity(item_id, current_user.id)
    if not success:
        return jsonify({'success': False, 'message': 'Failed to toggle'}), 400
    return jsonify({'success': True, 'completed': state})


@itinerary_bp.route('/<int:trip_id>/delete', methods=['POST'])
@login_required
def delete(trip_id):
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('itinerary.list_trips'))

    db.session.delete(trip)
    db.session.commit()
    flash('Trip and associated itinerary deleted.', 'info')
    return redirect(url_for('itinerary.list_trips'))


@itinerary_bp.route('/<int:trip_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(trip_id):
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('itinerary.list_trips'))

    destinations = Destination.query.order_by(Destination.name).all()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        dest_id = request.form.get('destination_id')
        start_str = request.form.get('start_date')
        end_str = request.form.get('end_date')
        notes = request.form.get('notes', '').strip()
        budget_val = request.form.get('estimated_budget')

        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Please enter valid dates.', 'danger')
            return render_template('itinerary/edit.html', trip=trip, destinations=destinations)

        if end_date < start_date:
            flash('End date cannot be earlier than start date.', 'danger')
            return render_template('itinerary/edit.html', trip=trip, destinations=destinations)

        if title:
            trip.title = title
        trip.destination_id = int(dest_id) if dest_id and dest_id.isdigit() else None
        trip.start_date = start_date
        trip.end_date = end_date
        trip.notes = notes
        if budget_val and trip.budget:
            try:
                trip.budget.estimated_budget = max(float(budget_val), 0.0)
            except ValueError:
                pass
        db.session.commit()
        flash('Trip details updated successfully!', 'success')
        return redirect(url_for('itinerary.details', trip_id=trip.id))

    return render_template('itinerary/edit.html', trip=trip, destinations=destinations)


@itinerary_bp.route('/activity/<int:item_id>/delete', methods=['POST'])
@login_required
def delete_activity(item_id):
    item = db.get_or_404(Itinerary, item_id)
    if item.trip.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('itinerary.list_trips'))
    trip_id = item.trip_id
    db.session.delete(item)
    db.session.commit()
    flash('Activity removed from itinerary.', 'info')
    return redirect(url_for('itinerary.details', trip_id=trip_id))


@itinerary_bp.route('/activity/<int:item_id>/edit', methods=['POST'])
@login_required
def edit_activity(item_id):
    item = db.get_or_404(Itinerary, item_id)
    if item.trip.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('itinerary.list_trips'))
    activity = request.form.get('activity', '').strip()
    if activity:
        item.activity = activity
    item.location = request.form.get('location', item.location or '').strip()
    item.start_time = request.form.get('start_time', item.start_time or '09:00 AM').strip()
    item.notes = request.form.get('notes', item.notes or '').strip()
    db.session.commit()
    flash('Activity updated.', 'success')
    return redirect(url_for('itinerary.details', trip_id=item.trip_id))


@itinerary_bp.route('/<int:trip_id>/status', methods=['POST'])
@login_required
def update_status(trip_id):
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('itinerary.list_trips'))
    new_status = request.form.get('status')
    if new_status in ['planned', 'ongoing', 'completed', 'cancelled']:
        trip.status = new_status
        db.session.commit()
        flash(f'Trip status updated to {new_status}.', 'success')
    return redirect(url_for('itinerary.details', trip_id=trip.id))


@itinerary_bp.route('/<int:trip_id>/summary')
@login_required
def trip_summary(trip_id):
    """Return JSON completion and expense summary for a trip."""
    trip = db.get_or_404(Trip, trip_id)
    if trip.traveler_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    return jsonify({
        'id': trip.id,
        'title': trip.title,
        'duration_days': trip.duration_days,
        'completion_percentage': trip.completion_percentage,
        'total_expense': trip.total_expense,
        'status': trip.status,
    })
