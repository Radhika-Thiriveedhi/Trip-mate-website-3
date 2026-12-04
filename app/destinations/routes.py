from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Destination, DestinationPlace, Favorite, Review

destinations_bp = Blueprint('destinations', __name__, url_prefix='/destinations')


@destinations_bp.route('/')
def list_destinations():
    category = request.args.get('category')
    search = request.args.get('q', '').strip()

    query = Destination.query
    if category and category != 'All':
        query = query.filter_by(category=category)
    if search:
        query = query.filter(
            (Destination.name.ilike(f'%{search}%')) |
            (Destination.state.ilike(f'%{search}%')) |
            (Destination.description.ilike(f'%{search}%'))
        )

    destinations = query.all()
    categories = ['All', 'Beach', 'Mountain', 'Heritage', 'Nature', 'City', 'Hill Station']

    return render_template(
        'destinations/list.html',
        destinations=destinations,
        categories=categories,
        selected_category=category or 'All',
        search_query=search
    )


@destinations_bp.route('/<int:dest_id>')
def details(dest_id):
    destination = db.get_or_404(Destination, dest_id)
    packages = destination.packages.filter_by(is_active=True).all()
    places = destination.places.all()
    reviews = destination.reviews.order_by(Review.created_at.desc()).all()
    
    is_favorited = False
    if current_user.is_authenticated:
        is_favorited = Favorite.query.filter_by(traveler_id=current_user.id, destination_id=destination.id).first() is not None

    return render_template(
        'destinations/details.html',
        destination=destination,
        packages=packages,
        places=places,
        reviews=reviews,
        is_favorited=is_favorited
    )


@destinations_bp.route('/<int:dest_id>/favorite', methods=['POST'])
@login_required
def toggle_favorite(dest_id):
    """Toggle a destination in the authenticated user's wishlist."""
    destination = db.get_or_404(Destination, dest_id)
    fav = Favorite.query.filter_by(traveler_id=current_user.id, destination_id=destination.id).first()
    if fav:
        db.session.delete(fav)
        flash(f'Removed {destination.name} from saved destinations.', 'info')
    else:
        new_fav = Favorite(traveler_id=current_user.id, destination_id=destination.id)
        db.session.add(new_fav)
        flash(f'Added {destination.name} to your wishlist!', 'success')
    db.session.commit()
    return redirect(request.referrer or url_for('destinations.details', dest_id=dest_id))


@destinations_bp.route('/category/<string:category_name>')
def by_category(category_name):
    destinations = Destination.query.filter(Destination.category.ilike(category_name)).all()
    categories = ['All', 'Beach', 'Mountain', 'Heritage', 'Nature', 'City', 'Hill Station']
    return render_template(
        'destinations/category.html',
        destinations=destinations,
        category_name=category_name,
        categories=categories
    )


@destinations_bp.route('/api/list')
def api_list():
    """Return active destinations as JSON with optional category filter."""
    category = request.args.get('category', '').strip()
    query = Destination.query
    if category and category.lower() != 'all':
        query = query.filter(Destination.category.ilike(category))
    items = query.order_by(Destination.name).all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'state': d.state,
        'category': d.category,
        'estimated_budget': d.estimated_budget,
        'average_rating': d.average_rating
    } for d in items])


@destinations_bp.route('/api/popular')
def api_popular():
    """Return popular destinations as JSON."""
    items = Destination.query.filter_by(is_popular=True).order_by(Destination.name).all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'state': d.state,
        'category': d.category,
        'estimated_budget': d.estimated_budget
    } for d in items])
