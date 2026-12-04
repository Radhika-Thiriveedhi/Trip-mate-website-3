import pytest
from app import create_app
from app.extensions import db
from app.models import User, Notification
from app.services.notification_service import create_notification, get_unread_count


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_notification_mark_single_read(app, client):
    with app.app_context():
        u = User(name="NotifUser", email="notif@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        n = create_notification(u.id, "Trip Reminder", "Your trip starts tomorrow", link="/traveler/dashboard")
        db.session.commit()
        assert get_unread_count(u.id) == 1
        nid = n.id
        uid = u.id

    client.post('/auth/login', data={'email': 'notif@test.com', 'password': 'pass123'})
    res = client.get(f'/notifications/{nid}/read', follow_redirects=False)
    assert res.status_code == 302
    with app.app_context():
        assert get_unread_count(uid) == 0


def test_notification_mark_all_read(app, client):
    with app.app_context():
        u = User(name="BulkNotif", email="bulknotif@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        create_notification(u.id, "Alert 1", "Message 1")
        create_notification(u.id, "Alert 2", "Message 2")
        db.session.commit()
        uid = u.id

    client.post('/auth/login', data={'email': 'bulknotif@test.com', 'password': 'pass123'})
    res = client.post('/notifications/mark-all-read', follow_redirects=True)
    assert b'All notifications marked as read' in res.data
    with app.app_context():
        assert get_unread_count(uid) == 0


def test_notifications_unread_api(app, client):
    with app.app_context():
        u = User(name="ApiNotif", email="apinotif@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()
        create_notification(u.id, "Booking Update", "Confirmed")
        db.session.commit()

    assert client.get('/notifications/api/unread-count', follow_redirects=False).status_code == 302
    client.post('/auth/login', data={'email': 'apinotif@test.com', 'password': 'pass123'})
    res = client.get('/notifications/api/unread-count')
    assert res.status_code == 200
    assert res.get_json()['unread_count'] == 1
