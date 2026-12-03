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
            u = User(name=f'{role} User', email=f'{role}@rbac.test', role=role, status='active')
            u.set_password('pass123')
            db.session.add(u)
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
