from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, Destination, TravelPackage, Booking, Hotel, Review, TransportOption, DestinationPlace
from app.utils.decorators import admin_required
from app.services.report_service import ReportService

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    metrics = ReportService.get_admin_metrics()
    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(6).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(6).all()
    return render_template('admin/dashboard.html', metrics=metrics, recent_bookings=recent_bookings, recent_users=recent_users)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    role_filter = request.args.get('role')
    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    all_users = query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users, current_filter=role_filter)


@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own administrative account.', 'warning')
        return redirect(url_for('admin.users'))

    user.status = 'inactive' if user.status == 'active' else 'active'
    db.session.commit()
    flash(f"User {user.name} status updated to {user.status}.", 'info')
    return redirect(url_for('admin.users'))


@admin_bp.route('/agents')
@login_required
@admin_required
def agents():
    agents_list = User.query.filter_by(role='agent').order_by(User.created_at.desc()).all()
    return render_template('admin/agents.html', agents=agents_list)


@admin_bp.route('/hotels')
@login_required
@admin_required
def hotels():
    all_hotels = Hotel.query.order_by(Hotel.created_at.desc()).all()
    return render_template('admin/hotels.html', hotels=all_hotels)


@admin_bp.route('/destinations')
@login_required
@admin_required
def destinations():
    dest_list = Destination.query.order_by(Destination.name).all()
    return render_template('admin/destinations.html', destinations=dest_list)


@admin_bp.route('/destinations/create', methods=['POST'])
@login_required
@admin_required
def create_destination():
    name = request.form.get('name', '').strip()
    state = request.form.get('state', '').strip()
    country = request.form.get('country', 'India').strip()
    category = request.form.get('category', 'Nature')
    best_time = request.form.get('best_time_to_visit', 'October - March')
    budget = float(request.form.get('estimated_budget', 15000.0))
    image = request.form.get('image', '').strip()
    description = request.form.get('description', '').strip()
    is_popular = bool(request.form.get('is_popular'))
    is_recommended = bool(request.form.get('is_recommended'))

    dest = Destination(
        name=name,
        state=state,
        country=country,
        category=category,
        best_time_to_visit=best_time,
        estimated_budget=budget,
        image=image or 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800&auto=format&fit=crop&q=80',
        description=description,
        is_popular=is_popular,
        is_recommended=is_recommended
    )
    db.session.add(dest)
    db.session.commit()
    flash(f'Destination {dest.name} created successfully!', 'success')
    return redirect(url_for('admin.destinations'))


@admin_bp.route('/packages')
@login_required
@admin_required
def packages():
    all_packages = TravelPackage.query.order_by(TravelPackage.created_at.desc()).all()
    return render_template('admin/packages.html', packages=all_packages)


@admin_bp.route('/bookings')
@login_required
@admin_required
def bookings():
    all_bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=all_bookings)


@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    metrics = ReportService.get_admin_metrics()
    return render_template('admin/analytics.html', metrics=metrics)


@admin_bp.route('/transportation', methods=['GET', 'POST'])
@login_required
@admin_required
def transportation():
    if request.method == 'POST':
        opt = TransportOption(
            provider_name=request.form.get('provider_name', '').strip(),
            type=request.form.get('type', 'Bus'),
            source=request.form.get('source', '').strip(),
            destination=request.form.get('destination', '').strip(),
            price=float(request.form.get('price', 500.0)),
            capacity=int(request.form.get('capacity', 40)),
            remaining_seats=int(request.form.get('capacity', 40)),
            schedule=request.form.get('schedule', 'Daily 08:00 AM').strip(),
            duration_estimate=request.form.get('duration_estimate', '4 Hours').strip(),
            is_active=True
        )
        db.session.add(opt)
        db.session.commit()
        flash('Transport option added successfully!', 'success')
        return redirect(url_for('admin.transportation'))

    options = TransportOption.query.order_by(TransportOption.id.desc()).all()
    return render_template('admin/transportation.html', options=options)


@admin_bp.route('/reviews')
@login_required
@admin_required
def reviews():
    all_reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template('admin/reviews.html', reviews=all_reviews)


@admin_bp.route('/reviews/<int:review_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_review(review_id):
    rev = db.get_or_404(Review, review_id)
    db.session.delete(rev)
    db.session.commit()
    flash('Review removed by moderator.', 'info')
    return redirect(url_for('admin.reviews'))


@admin_bp.route('/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def settings():
    if request.method == 'POST':
        flash('Platform configuration settings saved.', 'success')
        return redirect(url_for('admin.settings'))
    return render_template('admin/settings.html')
