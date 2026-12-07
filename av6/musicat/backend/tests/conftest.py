import pytest
from app import create_app
from app.extensions import db
from app.models import Usuario
from werkzeug.security import generate_password_hash

@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "JWT_SECRET_KEY": "test"})
    with app.app_context():
        db.create_all()
        db.session.add_all([Usuario(nome="Autor", email="a@a.com", senha_hash=generate_password_hash("senha123")), Usuario(nome="Outro", email="b@b.com", senha_hash=generate_password_hash("senha123")), Usuario(nome="Admin", email="c@c.com", senha_hash=generate_password_hash("senha123"), papel="admin")])
        db.session.commit()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
