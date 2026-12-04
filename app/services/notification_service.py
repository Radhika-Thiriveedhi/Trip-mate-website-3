from app.extensions import db
from app.models import Notification


def create_notification(user_id, title, message, category='info', link=None):
    """Stage a new unread notification entry for the target user inside the current session."""
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        category=category,
        link=link,
        is_read=False
    )
    db.session.add(notif)
    return notif


def get_unread_count(user_id):
    """Returns total unread notification count for a user."""
    return Notification.query.filter_by(user_id=user_id, is_read=False).count()


def mark_all_as_read(user_id):
    """Marks all unread notifications as read for a user."""
    updated = Notification.query.filter_by(user_id=user_id, is_read=False).update({Notification.is_read: True})
    db.session.commit()
    return updated
