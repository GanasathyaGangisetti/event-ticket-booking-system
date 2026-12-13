
from fastapi import FastAPI
from app.database import create_tables
from app.routers.auth import router as auth_router
from app.routers.event import router as events_router
from app.routers.booking import router as booking_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Event Ticket Booking System",
    description="Backend APIs for managing events and ticket bookings",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(booking_router)


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def home():
    return {
        "message": "Welcome to Event Ticket Booking System!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
