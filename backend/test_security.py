
from jose import jwt

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)


def test_password_is_hashed():
    password = "TestPassword123"

    hashed = hash_password(password)

    assert hashed != password


def test_correct_password_verification():
    password = "TestPassword123"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_wrong_password_verification():
    hashed = hash_password("TestPassword123")

    assert not verify_password("WrongPassword", hashed)


def test_jwt_token_generation():
    token = create_access_token({
        "sub": "1",
        "role": "user"
    })

    assert isinstance(token, str)
    assert len(token) > 0


def test_jwt_token_contains_user_details():
    token = create_access_token({
        "sub": "1",
        "role": "admin"
    })

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert payload["sub"] == "1"
    assert payload["role"] == "admin"
    assert "exp" in payload
