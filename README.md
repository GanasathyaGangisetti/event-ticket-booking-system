
# EventHub – Event Ticket Booking System

EventHub is a full-stack event ticket booking application that allows users to discover events, book tickets, view their bookings, and cancel reservations. It also provides an admin dashboard to manage events and ticket availability.

## Features

### User Features
- User registration and login.
- Secure authentication using JWT.
- Browse upcoming events.
- Search and filter events.
- Book tickets with quantity validation.
- View personal booking history.
- Cancel bookings.
- Automatically restore available seats after cancellation.

### Admin Features
- Admin-only dashboard.
- Create new events.
- View and update existing events.
- Add seats to existing events.
- Delete events when booking history does not exist.
- Role-based access control.

## Technology Stack

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- Passlib

### Frontend
- React
- Vite
- Tailwind CSS
- JavaScript

### Testing
- Pytest
- FastAPI TestClient
- SQLite in-memory database for tests

## Project Structure

```text
event-ticket-booking-system/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── database.py
│   │   ├── main.py
│   │   └── security.py
│   │
│   ├── test_security.py
│   ├── test_auth.py
│   ├── test_events.py
│   ├── test_bookings.py
│   └── requirements.txt
│
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── App.jsx
│
├── prompts/
├── screenshots/
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/GanasathyaGangisetti/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables in `backend/.env`:

```env
SECRET_KEY=your_generated_secret_key
```

Use your own securely generated secret key. Do not commit `.env` to GitHub.

Start the backend server:

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Login and receive JWT |
| GET | `/api/events/` | List upcoming events |
| GET | `/api/events/search` | Search and filter events |
| POST | `/api/events/` | Create an event (Admin) |
| PUT | `/api/events/{event_id}` | Update an event (Admin) |
| DELETE | `/api/events/{event_id}` | Delete an event (Admin) |
| POST | `/api/events/{event_id}/add-seats` | Add seats (Admin) |
| POST | `/api/events/{event_id}/book` | Book event tickets |
| GET | `/api/bookings/me` | View personal bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Cancel a booking |

## Running Tests

Navigate to the backend directory:

```bash
cd backend
```

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Results

**35 tests passed successfully.**

| Test File | Tests |
|---|---:|
| test_security.py | 5 |
| test_auth.py | 6 |
| test_events.py | 11 |
| test_bookings.py | 13 |
| **Total** | **35** |

Tests cover authentication, authorization, event management, ticket booking, seat availability, booking history, and cancellation.

## Screenshots

Application screenshots are available in the `screenshots/` directory.

## Security

- Passwords are hashed before storage.
- JWT is used for authentication.
- Admin operations require admin authorization.
- Users can access and cancel only their own bookings.
- Environment secrets are stored outside source control.

## Author

Developed as a full-stack Event Ticket Booking System project.


## My AI Usage

I used ChatGPT as an AI assistance tool during the development of EventHub.

AI assistance was used for:
- Understanding project requirements and breaking them into development tasks.
- Discussing backend and frontend architecture.
- Assistance with FastAPI, React, authentication, and API implementation.
- Debugging errors and understanding their causes.
- Designing and writing automated test cases using Pytest.
- Improving code readability and project documentation.
- Preparing the README and organizing project deliverables.

I reviewed, tested, and integrated the suggested changes into the project. I am responsible for understanding the implementation and verifying the application's functionality.

## AI Conversation History

The `prompts/` directory contains the AI conversation history used during project development.
