from flask import Blueprint, render_template, request, jsonify
from app.models import Destination, TravelPackage, Review, Hotel, TransportOption

public_bp = Blueprint('public', __name__)


@public_bp.route('/')
def landing():
    """Render public homepage with featured destinations, packages, hotels, and reviews."""
    featured_destinations = Destination.query.filter_by(is_popular=True).limit(6).all()
    if not featured_destinations:
        featured_destinations = Destination.query.limit(6).all()

    featured_packages = TravelPackage.query.filter_by(is_active=True).limit(6).all()
    featured_hotels = Hotel.query.filter_by(status='active').limit(4).all()
    testimonials = Review.query.order_by(Review.created_at.desc()).limit(3).all()

    return render_template(
        'landing.html',
        destinations=featured_destinations,
        packages=featured_packages,
        hotels=featured_hotels,
        testimonials=testimonials
    )


@public_bp.route('/about')
def about():
    return render_template('about.html')


@public_bp.route('/contact')
def contact():
    return render_template('contact.html')


@public_bp.route('/health')
def health():
    """Health check endpoint returning service status."""
    return jsonify({'status': 'ok', 'service': 'TripMate'}), 200
