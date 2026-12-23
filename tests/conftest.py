import pytest
from app import create_app
from app.config import Config
from app.extensions import db
from app.models import User


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite://"   # база в памяти, не трогает app.db
    WTF_CSRF_ENABLED = False                # в тестах отправляем формы без токена


@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def make_user(app):
    """Создаёт пользователя в тестовой базе и возвращает его."""
    def _make(username="user1", email="user1@example.com", password="secret123"):
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user
    return _make


@pytest.fixture
def login(client):
    """Входит под указанным пользователем через форму логина."""
    def _login(email="user1@example.com", password="secret123"):
        return client.post(
            "/auth/login",
            data={"email": email, "password": password},
            follow_redirects=True,
        )
    return _login