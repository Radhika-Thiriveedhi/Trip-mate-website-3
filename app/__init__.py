import os
from flask import Flask, render_template
from config import config
from app.extensions import db, login_manager
from app.utils.helpers import format_currency, format_date


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register template filters and context processors
    app.jinja_env.filters['currency'] = format_currency
    app.jinja_env.filters['date_format'] = format_date
    app.jinja_env.globals['min'] = min
    app.jinja_env.globals['max'] = max

    @app.context_processor
    def inject_global_data():
        from datetime import date
        from flask_login import current_user
        from app.models import Notification
        unread_count = 0
        if current_user.is_authenticated:
            unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
        return dict(unread_notifications_count=unread_count, today_iso=date.today().isoformat())

    # Register blueprints
    from app.public import public_bp
    from app.auth import auth_bp
    from app.destinations import destinations_bp
    from app.packages import packages_bp
    from app.itinerary import itinerary_bp
    from app.bookings import bookings_bp
    from app.hotels import hotels_bp
    from app.transportation import transportation_bp
    from app.budget import budget_bp
    from app.reviews import reviews_bp
    from app.notifications import notifications_bp
    from app.reports import reports_bp
    from app.traveler import traveler_bp
    from app.agents import agents_bp
    from app.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(destinations_bp)
    app.register_blueprint(packages_bp)
    app.register_blueprint(itinerary_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(hotels_bp)
    app.register_blueprint(transportation_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(traveler_bp)
    app.register_blueprint(agents_bp)
    app.register_blueprint(admin_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        return response

    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('403.html'), 403

    return app
