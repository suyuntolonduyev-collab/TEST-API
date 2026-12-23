from app.auth.routes import is_safe_next
from app.models import User


# --- Публичные страницы ---

def test_index_opens(client):
    response = client.get("/")
    assert response.status_code == 200


# --- Регистрация ---

def test_register_creates_user(client):
    response = client.post(
        "/auth/register",
        data={
            "username": "newuser",
            "email": "new@example.com",
            "password": "secret123",
            "password2": "secret123",
        },
    )
    assert response.status_code == 302
    user = User.query.filter_by(email="new@example.com").first()
    assert user is not None
    assert user.username == "newuser"
    assert user.check_password("secret123")
    assert user.password_hash != "secret123"


def test_register_rejects_duplicate_email(client, make_user):
    make_user(username="user1", email="user1@example.com")
    response = client.post(
        "/auth/register",
        data={
            "username": "other",
            "email": "user1@example.com",
            "password": "secret123",
            "password2": "secret123",
        },
    )
    assert response.status_code == 200
    assert "уже зарегистрирован" in response.get_data(as_text=True)
    assert User.query.count() == 1


# --- Вход и выход ---

def test_login_success(make_user, login):
    make_user()
    response = login()
    assert "Добро пожаловать" in response.get_data(as_text=True)


def test_login_wrong_password(make_user, login):
    make_user()
    response = login(password="wrong-pass")
    assert "Неверный email или пароль" in response.get_data(as_text=True)


def test_logout_only_post(client):
    response = client.get("/auth/logout")
    assert response.status_code == 405


# --- Личный кабинет ---

def test_profile_redirects_anonymous(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_profile_shows_user_after_login(client, make_user, login):
    make_user(username="skier")
    login()
    response = client.get("/profile")
    assert response.status_code == 200
    assert "skier" in response.get_data(as_text=True)


# --- Защита от открытого редиректа ---

def test_safe_next_accepts_internal_paths():
    assert is_safe_next("/profile")
    assert is_safe_next("/auth/login?x=1")


def test_safe_next_rejects_external_targets():
    assert not is_safe_next(None)
    assert not is_safe_next("")
    assert not is_safe_next("https://evil.com")
    assert not is_safe_next("//evil.com")
    assert not is_safe_next("/\\evil.com")
    assert not is_safe_next("profile")


def test_login_ignores_external_next(client, make_user):
    make_user()
    response = client.post(
        "/auth/login",
        query_string={"next": "/\\evil.com"},
        data={"email": "user1@example.com", "password": "secret123"},
    )
    assert response.status_code == 302
    assert "evil.com" not in response.headers["Location"]


def test_login_keeps_internal_next(client, make_user):
    make_user()
    response = client.post(
        "/auth/login",
        query_string={"next": "/profile"},
        data={"email": "user1@example.com", "password": "secret123"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/profile")