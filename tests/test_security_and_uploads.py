import io
from werkzeug.datastructures import FileStorage
from app import create_app
from app.extensions import db
from app.utils.file_upload import allowed_file, save_uploaded_file


def test_security_response_headers_and_error_handlers():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        client = app.test_client()

        res = client.get('/health')
        assert res.status_code == 200
        assert res.headers.get('X-Content-Type-Options') == 'nosniff'
        assert res.headers.get('X-Frame-Options') == 'SAMEORIGIN'
        assert res.headers.get('Referrer-Policy') == 'strict-origin-when-cross-origin'

        res_404 = client.get('/missing-tripmate-route')
        assert res_404.status_code == 404
        db.session.remove()
        db.drop_all()


def test_allowed_file_and_save_uploaded_file(tmp_path):
    assert allowed_file('resort_photo.jpg') is True
    assert allowed_file('banner.WEBP') is True
    assert allowed_file('payload.exe') is False
    assert allowed_file('noextension') is False

    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    with app.app_context():
        good_fs = FileStorage(stream=io.BytesIO(b'fake-img-bytes'), filename='beach view.png')
        rel = save_uploaded_file(good_fs, subfolder='packages')
        assert rel is not None and rel.startswith('uploads/packages/')

        bad_fs = FileStorage(stream=io.BytesIO(b'<html></html>'), filename='evil.html')
        assert save_uploaded_file(bad_fs, subfolder='profiles') is None

        fallback_fs = FileStorage(stream=io.BytesIO(b'ok'), filename='pic.jpg')
        rel_fb = save_uploaded_file(fallback_fs, subfolder='../invalid')
        assert rel_fb is not None and rel_fb.startswith('uploads/profiles/')


def test_testing_config_session_cookies():
    app = create_app('testing')
    assert app.config['TESTING'] is True
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'


def test_safe_float_and_currency_edge_cases():
    from app.utils.helpers import format_currency, truncate_text, safe_float
    assert safe_float('2450.50') == 2450.5
    assert safe_float('bad-input', 10.0) == 10.0
    assert safe_float(None) == 0.0
    assert format_currency(0) == '₹0'
    assert truncate_text('TripMate Explorer', 8) == 'TripM...'


def test_demo_login_invalid_role_redirects():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        client = app.test_client()
        res = client.get('/auth/demo-login/unknown-role', follow_redirects=True)
        assert res.status_code == 200
        assert b'Invalid role specified' in res.data
        db.session.remove()
        db.drop_all()
