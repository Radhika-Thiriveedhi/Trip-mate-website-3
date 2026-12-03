import pytest
from app import create_app
from app.extensions import db
from app.models import User, Destination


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


def test_admin_toggle_user_status_and_self_guard(app, client):
    with app.app_context():
        admin = User(name="SuperAdmin", email="super@test.com", role="admin", status="active")
        admin.set_password("pass123")
        trav = User(name="TargetUser", email="target@test.com", role="traveler", status="active")
        trav.set_password("pass123")
        db.session.add_all([admin, trav])
        db.session.commit()
        aid, tid = admin.id, trav.id

    client.post('/auth/login', data={'email': 'super@test.com', 'password': 'pass123'})
    client.post(f'/admin/users/{tid}/toggle-status', follow_redirects=True)
    with app.app_context():
        assert db.session.get(User, tid).status == 'inactive'

    res_self = client.post(f'/admin/users/{aid}/toggle-status', follow_redirects=True)
    assert b'cannot deactivate your own' in res_self.data
