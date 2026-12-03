import pytest
from app import create_app
from app.extensions import db
from app.utils.helpers import format_currency, truncate_text, safe_int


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


def test_helper_functions():
    assert format_currency(18000) == "₹18,000"
    assert format_currency("bad") == "₹0"
    assert truncate_text("Hello world", 5) == "He..."
    assert safe_int("42") == 42
    assert safe_int("abc", 0) == 0
