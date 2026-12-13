from app.security import (
    hash_password,
    verify_password,
    create_access_token
)

password = "TestPassword123"

hashed = hash_password(password)

assert hashed != password
assert verify_password(password, hashed)
assert not verify_password("WrongPassword", hashed)

token = create_access_token({"sub": "1"})

assert isinstance(token, str)

print("All security tests passed!")