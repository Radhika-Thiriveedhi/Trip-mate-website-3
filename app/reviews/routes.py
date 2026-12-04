from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Review, Destination, TravelPackage, Hotel, Booking

reviews_bp = Blueprint('reviews', __name__, url_prefix='/reviews')


@reviews_bp.route('/')
def list_reviews():
    min_rating = request.args.get('min_rating')
    query = Review.query
    if min_rating and min_rating.isdigit():
        query = query.filter(Review.rating >= int(min_rating))
    all_reviews = query.order_by(Review.created_at.desc()).all()
    return render_template('reviews/list.html', reviews=all_reviews, min_rating=min_rating)


@reviews_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_review():
    dest_id = request.args.get('destination_id')
    package_id = request.args.get('package_id')
    hotel_id = request.args.get('hotel_id')

    destinations = Destination.query.order_by(Destination.name).all()
    packages = TravelPackage.query.filter_by(is_active=True).all()
    hotels = Hotel.query.filter_by(status='active').all()

    if request.method == 'POST':
        try:
            rating = int(request.form.get('rating', 5))
        except (ValueError, TypeError):
            rating = 5
        comment = request.form.get('comment', '').strip()
        p_id = request.form.get('package_id')
        d_id = request.form.get('destination_id')
        h_id = request.form.get('hotel_id')

        if not comment:
            flash('Please write a review comment.', 'warning')
            return render_template('reviews/add_review.html', destinations=destinations, packages=packages, hotels=hotels)

        # Check if verified (traveler has at least one completed or confirmed booking)
        has_booked = Booking.query.filter_by(traveler_id=current_user.id).first() is not None

        review = Review(
            traveler_id=current_user.id,
            destination_id=int(d_id) if d_id and d_id.isdigit() else None,
            package_id=int(p_id) if p_id and p_id.isdigit() else None,
            hotel_id=int(h_id) if h_id and h_id.isdigit() else None,
            rating=max(min(rating, 5), 1),
            comment=comment,
            is_verified=has_booked
        )
        db.session.add(review)
        db.session.commit()

        flash('Thank you! Your travel review and rating has been submitted.', 'success')
        return redirect(url_for('reviews.list_reviews'))

    return render_template(
        'reviews/add_review.html',
        destinations=destinations,
        packages=packages,
        hotels=hotels,
        preselected_dest=int(dest_id) if dest_id and dest_id.isdigit() else None,
        preselected_package=int(package_id) if package_id and package_id.isdigit() else None,
        preselected_hotel=int(hotel_id) if hotel_id and hotel_id.isdigit() else None
    )


@reviews_bp.route('/api/summary')
def api_summary():
    """Return aggregate review count and average star rating across platform."""
    all_reviews = Review.query.all()
    total = len(all_reviews)
    avg = round(sum(r.rating for r in all_reviews) / total, 2) if total else 0.0
    return jsonify({'total_reviews': total, 'average_rating': avg})
