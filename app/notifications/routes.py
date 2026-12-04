from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Notification
from app.services.notification_service import get_unread_count

notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')


@notifications_bp.route('/')
@login_required
def list_notifications():
    user_notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    return render_template('notifications/list.html', notifications=user_notifications)


@notifications_bp.route('/<int:notif_id>/read')
@login_required
def mark_read(notif_id):
    notif = db.get_or_404(Notification, notif_id)
    if notif.user_id == current_user.id:
        notif.is_read = True
        db.session.commit()
    if notif.link:
        return redirect(notif.link)
    return redirect(url_for('notifications.list_notifications'))


@notifications_bp.route('/mark-all-read', methods=['POST'])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({Notification.is_read: True})
    db.session.commit()
    flash('All notifications marked as read.', 'info')
    return redirect(url_for('notifications.list_notifications'))


@notifications_bp.route('/api/unread-count')
@login_required
def api_unread_count():
    """Return unread notification count for the authenticated user as JSON."""
    return jsonify({'unread_count': get_unread_count(current_user.id)})
