from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import TravelPackage, PackageInclusion, Destination, Booking, User
from app.utils.decorators import agent_required
from app.services.report_service import ReportService
from app.services.notification_service import create_notification
from app.utils.file_upload import save_uploaded_file

agents_bp = Blueprint('agents', __name__, url_prefix='/agents')


@agents_bp.route('/dashboard')
@login_required
@agent_required
def dashboard():
    """Render travel agent overview dashboard with earnings metrics."""
    metrics = ReportService.get_agent_metrics(current_user.id)
    return render_template('agents/dashboard.html', metrics=metrics)


@agents_bp.route('/packages')
@login_required
@agent_required
def packages():
    agent_packages = TravelPackage.query.filter_by(agent_id=current_user.id).order_by(TravelPackage.created_at.desc()).all()
    return render_template('agents/packages.html', packages=agent_packages)


@agents_bp.route('/packages/create', methods=['GET', 'POST'])
@login_required
@agent_required
def create_package():
    destinations = Destination.query.order_by(Destination.name).all()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        destination_id = request.form.get('destination_id')
        days = int(request.form.get('duration_days', 5))
        nights = int(request.form.get('duration_nights', 4))
        price = float(request.form.get('price', 15000.0))
        capacity = int(request.form.get('capacity', 20))
        accommodation = request.form.get('accommodation_type', '4-Star Hotel')
        transportation = request.form.get('transportation_type', 'Private AC Cab')
        meal = request.form.get('meal_info', 'Daily Breakfast Included')
        activities = request.form.get('activities_info', 'Guided Sightseeing & Boating')
        description = request.form.get('description', '').strip()

        image_url = None
        img_file = request.files.get('image')
        if img_file and img_file.filename != '':
            image_url = save_uploaded_file(img_file, subfolder='packages')

        if not title or price <= 0 or capacity <= 0:
            flash('Title, positive price, and positive capacity are required.', 'danger')
            return render_template('agents/create_package.html', destinations=destinations)

        pkg = TravelPackage(
            agent_id=current_user.id,
            destination_id=int(destination_id),
            title=title,
            duration_days=days,
            duration_nights=nights,
            price=price,
            capacity=capacity,
            remaining_capacity=capacity,
            accommodation_type=accommodation,
            transportation_type=transportation,
            meal_info=meal,
            activities_info=activities,
            description=description,
            image=image_url or "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=800&auto=format&fit=crop&q=80",
            is_active=True
        )
        db.session.add(pkg)
        db.session.flush()

        # Handle inclusions
        inclusions_text = request.form.get('inclusions', '')
        for line in inclusions_text.splitlines():
            item = line.strip()
            if item:
                db.session.add(PackageInclusion(package_id=pkg.id, description=item, type='inclusion'))

        # Handle exclusions
        exclusions_text = request.form.get('exclusions', '')
        for line in exclusions_text.splitlines():
            item = line.strip()
            if item:
                db.session.add(PackageInclusion(package_id=pkg.id, description=item, type='exclusion'))

        db.session.commit()
        flash(f'Package "{pkg.title}" published successfully!', 'success')
        return redirect(url_for('agents.packages'))

    return render_template('agents/create_package.html', destinations=destinations)


@agents_bp.route('/packages/<int:package_id>/edit', methods=['GET', 'POST'])
@login_required
@agent_required
def edit_package(package_id):
    pkg = db.get_or_404(TravelPackage, package_id)
    if pkg.agent_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('agents.packages'))

    destinations = Destination.query.order_by(Destination.name).all()

    if request.method == 'POST':
        pkg.title = request.form.get('title', '').strip()
        pkg.destination_id = int(request.form.get('destination_id'))
        pkg.duration_days = int(request.form.get('duration_days', 5))
        pkg.duration_nights = int(request.form.get('duration_nights', 4))
        pkg.price = float(request.form.get('price', 15000.0))
        old_cap = pkg.capacity
        new_cap = max(int(request.form.get('capacity', 20)), 1)
        pkg.capacity = new_cap
        pkg.remaining_capacity = max(pkg.remaining_capacity + (new_cap - old_cap), 0)
        pkg.accommodation_type = request.form.get('accommodation_type')
        pkg.transportation_type = request.form.get('transportation_type')
        pkg.meal_info = request.form.get('meal_info')
        pkg.activities_info = request.form.get('activities_info')
        pkg.description = request.form.get('description', '').strip()
        pkg.is_active = bool(request.form.get('is_active'))

        db.session.commit()
        flash('Package details updated successfully!', 'success')
        return redirect(url_for('agents.packages'))

    return render_template('agents/edit_package.html', package=pkg, destinations=destinations)


@agents_bp.route('/bookings')
@login_required
@agent_required
def bookings():
    pkg_ids = [p.id for p in current_user.packages_created.all()]
    all_bookings = Booking.query.filter(Booking.package_id.in_(pkg_ids)).order_by(Booking.booking_date.desc()).all() if pkg_ids else []
    return render_template('agents/bookings.html', bookings=all_bookings)


@agents_bp.route('/bookings/<int:booking_id>/update-status', methods=['POST'])
@login_required
@agent_required
def update_booking_status(booking_id):
    booking = db.get_or_404(Booking, booking_id)
    if booking.package.agent_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('agents.bookings'))

    new_status = request.form.get('status')
    if new_status in ['Confirmed', 'Rejected', 'Completed']:
        booking.status = new_status
        create_notification(
            user_id=booking.traveler_id,
            title=f"Booking Status: {new_status}",
            message=f"Your booking {booking.booking_reference} for '{booking.package.title}' has been updated to {new_status}.",
            category="info",
            link=f"/bookings/{booking.id}"
        )
        db.session.commit()
        flash(f'Booking status updated to {new_status}.', 'success')
    else:
        flash('Invalid booking status selected.', 'warning')

    return redirect(url_for('agents.bookings'))


@agents_bp.route('/customers')
@login_required
@agent_required
def customers():
    pkg_ids = [p.id for p in current_user.packages_created.all()]
    customer_ids = db.session.query(Booking.traveler_id).filter(Booking.package_id.in_(pkg_ids)).distinct().all() if pkg_ids else []
    customer_ids = [cid[0] for cid in customer_ids]
    customers_list = User.query.filter(User.id.in_(customer_ids)).all() if customer_ids else []
    return render_template('agents/customers.html', customers=customers_list)


@agents_bp.route('/earnings')
@login_required
@agent_required
def earnings():
    metrics = ReportService.get_agent_metrics(current_user.id)
    return render_template('agents/earnings.html', metrics=metrics)


@agents_bp.route('/availability')
@login_required
@agent_required
def availability():
    agent_packages = TravelPackage.query.filter_by(agent_id=current_user.id).all()
    return render_template('agents/availability.html', packages=agent_packages)


@agents_bp.route('/reports')
@login_required
@agent_required
def reports():
    metrics = ReportService.get_agent_metrics(current_user.id)
    return render_template('agents/reports.html', metrics=metrics)


@agents_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@agent_required
def profile():
    if request.method == 'POST':
        company = request.form.get('company_name', '').strip()
        phone = request.form.get('phone', '').strip()
        bio = request.form.get('bio', '').strip()
        if company:
            current_user.company_name = company
        current_user.phone = phone
        current_user.bio = bio
        db.session.commit()
        flash('Agency profile updated!', 'success')
        return redirect(url_for('agents.profile'))
    return render_template('agents/profile.html')
