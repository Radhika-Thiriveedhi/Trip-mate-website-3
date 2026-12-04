import pytest
from app import create_app
from app.extensions import db
from app.models import User, Destination, Review


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_review_ratings(app):
    with app.app_context():
        traveler = User(name="Reviewer", email="reviewer@test.com", role="traveler")
        traveler.set_password("pass")
        dest = Destination(name="Jaipur", state="Rajasthan", category="Heritage", description="Palaces")
        db.session.add_all([traveler, dest])
        db.session.commit()

        rev1 = Review(traveler_id=traveler.id, destination_id=dest.id, rating=5, comment="Magnificent palaces!")
        rev2 = Review(traveler_id=traveler.id, destination_id=dest.id, rating=4, comment="Great cultural experience.")
        db.session.add_all([rev1, rev2])
        db.session.commit()

        assert dest.review_count == 2
        assert dest.average_rating == 4.5


def test_http_submit_review(app, client):
    with app.app_context():
        u = User(name="RevUser", email="revuser@test.com", role="traveler", status="active")
        u.set_password("pass123")
        d = Destination(name="Kerala", state="Kerala", category="Nature", description="Backwaters")
        db.session.add_all([u, d])
        db.session.commit()
        did = d.id

    client.post('/auth/login', data={'email': 'revuser@test.com', 'password': 'pass123'})
    res = client.post('/reviews/add', data={
        'destination_id': did,
        'rating': 5,
        'comment': 'Unforgettable backwater stay!'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Unforgettable backwater stay!' in res.data


def test_admin_delete_review(app, client):
    with app.app_context():
        admin = User(name="AdminRev", email="adminrev@test.com", role="admin", status="active")
        admin.set_password("pass123")
        trav = User(name="SpamUser", email="spam@test.com", role="traveler", status="active")
        trav.set_password("pass123")
        db.session.add_all([admin, trav])
        db.session.commit()
        rev = Review(traveler_id=trav.id, rating=1, comment="Spam comment")
        db.session.add(rev)
        db.session.commit()
        rid = rev.id

    client.post('/auth/login', data={'email': 'adminrev@test.com', 'password': 'pass123'})
    res = client.post(f'/admin/reviews/{rid}/delete', follow_redirects=True)
    assert b'removed by moderator' in res.data
    with app.app_context():
        assert db.session.get(Review, rid) is None


def test_invalid_rating_defaults_to_five(app, client):
    with app.app_context():
        u = User(name="SafeRev", email="saferev@example.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.commit()

    client.post('/auth/login', data={'email': 'saferev@example.com', 'password': 'pass123'})
    res = client.post('/reviews/add', data={'rating': 'invalid', 'comment': 'Great service!'}, follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        rev = Review.query.filter_by(comment='Great service!').first()
        assert rev is not None and rev.rating == 5


def test_reviews_api_summary_empty_and_populated(app, client):
    empty_res = client.get('/reviews/api/summary')
    assert empty_res.status_code == 200
    assert empty_res.get_json() == {'total_reviews': 0, 'average_rating': 0.0}

    with app.app_context():
        u = User(name="SumRev", email="sumrev@test.com", role="traveler", status="active")
        u.set_password("pass123")
        db.session.add(u)
        db.session.flush()
        db.session.add(Review(traveler_id=u.id, rating=5, comment="Great!"))
        db.session.add(Review(traveler_id=u.id, rating=4, comment="Nice!"))
        db.session.commit()

    res = client.get('/reviews/api/summary')
    assert res.status_code == 200
    assert res.get_json() == {'total_reviews': 2, 'average_rating': 4.5}
