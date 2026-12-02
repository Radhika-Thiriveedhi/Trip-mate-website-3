from app.extensions import db
from app.models import Notification


def create_notification(user_id, title, message, category='info', link=None):
    """Creates a notification record for a given user."""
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
