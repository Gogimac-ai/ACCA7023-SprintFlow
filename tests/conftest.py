import pytest
from app import create_app, db

@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.test_client() as client:
        with app.app_context():
            db.drop_all()
            db.create_all()
        yield client
