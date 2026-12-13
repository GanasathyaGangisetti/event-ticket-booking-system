
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


# Request schema: User sends the number of tickets
class BookingCreate(BaseModel):
    tickets: int = Field(..., ge=1)


# Response schema: Details returned after successful booking
class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booking_datetime: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)
