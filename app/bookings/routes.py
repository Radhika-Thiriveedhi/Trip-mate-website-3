from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from app.extensions import db
from app.services.report_service import ReportService
from flask_login import login_required, current_user
from app.models import Booking
from app.services.booking_service import BookingService

bookings_bp = Blueprint('bookings', __name__, url_prefix='/bookings')


@bookings_bp.route('/')
@login_required
def list_bookings():
    status_filter = request.args.get('status', '').strip()
    query = None
    if current_user.is_traveler:
        query = Booking.query.filter_by(traveler_id=current_user.id)
    elif current_user.is_admin:
        query = Booking.query
    elif current_user.is_agent:
        pkg_ids = [p.id for p in current_user.packages_created.all()]
        query = Booking.query.filter(Booking.package_id.in_(pkg_ids)) if pkg_ids else None

    if query is not None and status_filter in ['Confirmed', 'Pending', 'Cancelled', 'Completed', 'Rejected']:
        query = query.filter_by(status=status_filter)

    bookings = query.order_by(Booking.booking_date.desc()).all() if query is not None else []
    return render_template('bookings/list.html', bookings=bookings, selected_status=status_filter)


@bookings_bp.route('/<int:booking_id>')
@login_required
def details(booking_id):
    booking = db.get_or_404(Booking, booking_id)

    # Permission check: traveler, package's agent, or admin
    if current_user.role == 'traveler' and booking.traveler_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('bookings.list_bookings'))

    return render_template('bookings/details.html', booking=booking)


@bookings_bp.route('/<int:booking_id>/confirmation')
@login_required
def confirmation(booking_id):
    booking = db.get_or_404(Booking, booking_id)
    if booking.traveler_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('bookings.list_bookings'))

    return render_template('bookings/confirmation.html', booking=booking)


@bookings_bp.route('/<int:booking_id>/cancel', methods=['GET', 'POST'])
@login_required
def cancel(booking_id):
    if request.method == 'GET':
        booking = db.get_or_404(Booking, booking_id)
        if booking.traveler_id != current_user.id:
            flash('Unauthorized.', 'danger')
            return redirect(url_for('bookings.list_bookings'))
        return render_template('bookings/cancellation.html', booking=booking)
    reason = request.form.get('reason', '').strip()
    success, err = BookingService.cancel_booking(booking_id, current_user.id, reason)
    if err:
        flash(err, 'danger')
    else:
        flash('Booking has been cancelled. Your refund has been initiated.', 'info')

    return redirect(url_for('bookings.details', booking_id=booking_id))


@bookings_bp.route('/<int:booking_id>/pdf')
@login_required
def download_pdf(booking_id):
    booking = db.get_or_404(Booking, booking_id)
    if current_user.role == 'traveler' and booking.traveler_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('bookings.list_bookings'))
    pdf_buf = ReportService.generate_booking_voucher_pdf(booking)
    return send_file(
        pdf_buf,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"{booking.booking_reference}_voucher.pdf"
    )
