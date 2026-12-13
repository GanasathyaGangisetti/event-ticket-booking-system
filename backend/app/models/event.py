from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    venue = Column(String, nullable=False)
    category = Column(String, nullable=False)
    event_datetime = Column(DateTime, nullable=False)
    ticket_price = Column(Float, nullable=False)
    available_seats = Column(Integer, nullable=False)