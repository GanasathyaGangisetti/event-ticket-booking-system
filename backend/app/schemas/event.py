from pydantic import BaseModel, ConfigDict
from datetime import datetime


class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float
    available_seats: int


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float
    available_seats: int

    model_config = ConfigDict(from_attributes=True)