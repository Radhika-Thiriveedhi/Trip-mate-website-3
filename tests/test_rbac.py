import pytest
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        for role in ['traveler', 'agent', 'hotel', 'admin']:
            u = User(name=f'{role} User', email=f'{role}_rbac@example.com', role=role, status='active')
            u.set_password('pass123')
            db.session.add(u)
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_traveler_cannot_access_partner_or_admin_dashboards(client):
    client.post('/auth/login', data={'email': 'traveler_rbac@example.com', 'password': 'pass123'})
    for protected in ['/admin/dashboard', '/agents/dashboard', '/hotels/dashboard']:
        res = client.get(protected, follow_redirects=False)
        assert res.status_code == 302

    res_admin = client.get('/admin/dashboard', follow_redirects=True)
    assert b'Access denied' in res_admin.data
