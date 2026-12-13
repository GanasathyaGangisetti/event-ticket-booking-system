
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.user import User


# ==================================================
# TEST DATABASE CONFIGURATION
# ==================================================

# Use a separate in-memory database for testing.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# ==================================================
# PYTEST CLIENT FIXTURE
# ==================================================

@pytest.fixture
def client():

    # Create fresh tables before each test.
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    # Replace the application's database dependency.
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Clean up after each test.
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def register_user(client, email, password="password123"):

    return client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": password
        }
    )


def login_user(client, email, password="password123"):

    response = client.post(
        "/api/auth/login",
        data={
            "username": email,
            "password": password
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def create_admin(client):

    register_user(client, "admin@example.com")

    # Update the role in the test database.
    db = TestingSessionLocal()

    try:
        user = db.query(User).filter(
            User.email == "admin@example.com"
        ).first()

        assert user is not None

        user.role = "admin"
        db.commit()

    finally:
        db.close()

    return login_user(client, "admin@example.com")


def create_normal_user(client):

    register_user(client, "normal@example.com")

    return login_user(client, "normal@example.com")


def create_event_data(event_code="TEST101"):

    return {
        "event_code": event_code,
        "name": "Python Conference",
        "venue": "Hyderabad Convention Centre",
        "category": "Technology",
        "event_datetime": "2027-06-20T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }


# ==================================================
# EVENT CREATION TESTS
# ==================================================

def test_admin_can_create_event(client):

    token = create_admin(client)

    response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "TEST101"
    assert response.json()["available_seats"] == 100


def test_duplicate_event_code_is_rejected(client):

    token = create_admin(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    first_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers=headers
    )

    second_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers=headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert (
        second_response.json()["detail"]
        == "Event code already exists"
    )


def test_normal_user_cannot_create_event(client):

    token = create_normal_user(client)

    response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403

    assert (
        response.json()["detail"]
        == "Only admins can perform this operation"
    )


def test_event_creation_requires_login(client):

    response = client.post(
        "/api/events/",
        json=create_event_data()
    )

    assert response.status_code == 401


# ==================================================
# EVENT LISTING TESTS
# ==================================================

def test_anyone_can_view_upcoming_events(client):

    token = create_admin(client)

    client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    response = client.get("/api/events/")

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert (
        response.json()[0]["event_code"]
        == "TEST101"
    )


# ==================================================
# EVENT UPDATE TESTS
# ==================================================

def test_admin_can_update_event(client):

    token = create_admin(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers=headers
    )

    event_id = create_response.json()["id"]

    updated_data = create_event_data()

    updated_data["name"] = "Updated Python Conference"
    updated_data["ticket_price"] = 600

    response = client.put(
        f"/api/events/{event_id}",
        json=updated_data,
        headers=headers
    )

    assert response.status_code == 200

    assert (
        response.json()["name"]
        == "Updated Python Conference"
    )

    assert response.json()["ticket_price"] == 600


def test_normal_user_cannot_update_event(client):

    admin_token = create_admin(client)

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    event_id = create_response.json()["id"]

    normal_token = create_normal_user(client)

    response = client.put(
        f"/api/events/{event_id}",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {normal_token}"
        }
    )

    assert response.status_code == 403


# ==================================================
# ADD SEATS TESTS
# ==================================================

def test_admin_can_add_seats(client):

    token = create_admin(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers=headers
    )

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats?seats=50",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 150


def test_normal_user_cannot_add_seats(client):

    admin_token = create_admin(client)

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    event_id = create_response.json()["id"]

    normal_token = create_normal_user(client)

    response = client.post(
        f"/api/events/{event_id}/add-seats?seats=50",
        headers={
            "Authorization": f"Bearer {normal_token}"
        }
    )

    assert response.status_code == 403


# ==================================================
# DELETE EVENT TESTS
# ==================================================

def test_admin_can_delete_event_without_bookings(client):

    token = create_admin(client)

    headers = {
        "Authorization": f"Bearer {token}"
    }

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers=headers
    )

    event_id = create_response.json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=headers
    )

    assert response.status_code == 200

    events_response = client.get("/api/events/")

    assert len(events_response.json()) == 0


def test_normal_user_cannot_delete_event(client):

    admin_token = create_admin(client)

    create_response = client.post(
        "/api/events/",
        json=create_event_data(),
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    event_id = create_response.json()["id"]

    normal_token = create_normal_user(client)

    response = client.delete(
        f"/api/events/{event_id}",
        headers={
            "Authorization": f"Bearer {normal_token}"
        }
    )

    assert response.status_code == 403
