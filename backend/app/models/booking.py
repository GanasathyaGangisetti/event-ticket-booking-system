
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)

    tickets = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)

    booking_datetime = Column(DateTime, nullable=False)
    status = Column(String(20), default="confirmed", nullable=False)
