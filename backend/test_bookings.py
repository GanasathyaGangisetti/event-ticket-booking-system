
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.models.event import Event


# ==================================================
# TEST DATABASE CONFIGURATION
# ==================================================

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
# PYTEST FIXTURE
# ==================================================

@pytest.fixture
def client():

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def register_user(client, email):
    return client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "password123"
        }
    )


def login_user(client, email):
    response = client.post(
        "/api/auth/login",
        data={
            "username": email,
            "password": "password123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def create_user_and_token(client, email):
    register_user(client, email)
    return login_user(client, email)


def create_event(client, event_code="BOOK101", seats=10, event_date="2027-06-20T10:00:00"):
    admin_email = "admin@example.com"

    register_user(client, admin_email)

    db = TestingSessionLocal()

    try:
        admin = db.query(User).filter(
            User.email == admin_email
        ).first()

        admin.role = "admin"
        db.commit()
    finally:
        db.close()

    admin_token = login_user(client, admin_email)

    response = client.post(
        "/api/events/",
        json={
            "event_code": event_code,
            "name": "Python Conference",
            "venue": "Hyderabad Convention Centre",
            "category": "Technology",
            "event_datetime": event_date,
            "ticket_price": 500,
            "available_seats": seats
        },
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 201

    return response.json()


def get_event(event_id):
    db = TestingSessionLocal()

    try:
        return db.query(Event).filter(
            Event.id == event_id
        ).first().available_seats
    finally:
        db.close()


# ==================================================
# BOOKING TESTS
# ==================================================

def test_user_can_book_tickets(client):

    event = create_event(client)

    token = create_user_and_token(
        client,
        "booking@example.com"
    )

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 201
    assert response.json()["tickets"] == 2
    assert response.json()["total_price"] == 1000
    assert response.json()["status"] == "confirmed"


def test_available_seats_decrease_after_booking(client):

    event = create_event(client, seats=10)

    token = create_user_and_token(
        client,
        "seats@example.com"
    )

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 201
    assert get_event(event["id"]) == 7


def test_booking_fails_when_seats_are_insufficient(client):

    event = create_event(client, seats=2)

    token = create_user_and_token(
        client,
        "insufficient@example.com"
    )

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 5},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 400
    assert get_event(event["id"]) == 2


def test_booking_fails_for_zero_tickets(client):

    event = create_event(client)

    token = create_user_and_token(
        client,
        "zero@example.com"
    )

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 0},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 422


def test_booking_fails_for_past_event(client):

    event = create_event(
        client,
        event_date="2020-01-01T10:00:00"
    )

    token = create_user_and_token(
        client,
        "past@example.com"
    )

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 400


def test_booking_requires_login(client):

    event = create_event(client)

    response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1}
    )

    assert response.status_code == 401


# ==================================================
# MY BOOKINGS TESTS
# ==================================================

def test_user_can_view_own_bookings(client):

    event = create_event(client)

    token = create_user_and_token(
        client,
        "mybookings@example.com"
    )

    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    response = client.get(
        "/api/bookings/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tickets"] == 2


def test_user_can_only_view_own_bookings(client):

    event = create_event(client)

    user1_token = create_user_and_token(
        client,
        "user1@example.com"
    )

    user2_token = create_user_and_token(
        client,
        "user2@example.com"
    )

    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {user1_token}"
        }
    )

    response = client.get(
        "/api/bookings/me",
        headers={
            "Authorization": f"Bearer {user2_token}"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 0


# ==================================================
# CANCELLATION TESTS
# ==================================================

def test_user_can_cancel_own_booking(client):

    event = create_event(client, seats=10)

    token = create_user_and_token(
        client,
        "cancel@example.com"
    )

    booking_response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert get_event(event["id"]) == 10


def test_cannot_cancel_another_users_booking(client):

    event = create_event(client)

    user1_token = create_user_and_token(
        client,
        "owner@example.com"
    )

    user2_token = create_user_and_token(
        client,
        "other@example.com"
    )

    booking_response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {user1_token}"
        }
    )

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {user2_token}"
        }
    )

    assert response.status_code == 403


def test_cannot_cancel_booking_twice(client):

    event = create_event(client)

    token = create_user_and_token(
        client,
        "doublecancel@example.com"
    )

    booking_response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    booking_id = booking_response.json()["id"]

    first_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    second_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Booking is already cancelled"


def test_cancelled_booking_restores_available_seats(client):

    event = create_event(client, seats=10)

    token = create_user_and_token(
        client,
        "restore@example.com"
    )

    booking_response = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 4},
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert get_event(event["id"]) == 6

    booking_id = booking_response.json()["id"]

    client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert get_event(event["id"]) == 10


def test_cancellation_requires_login(client):

    response = client.post(
        "/api/bookings/1/cancel"
    )

    assert response.status_code == 401
