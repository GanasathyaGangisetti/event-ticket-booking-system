from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.schemas.event import EventCreate, EventResponse
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query
from datetime import datetime, date, timedelta

# Router setup
router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


# Add the create-event API here
@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    existing_event = db.query(Event).filter(
        Event.event_code == event_data.event_code
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists"
        )

    new_event = Event(**event_data.model_dump())

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event

@router.get(
    "/",
    response_model=list[EventResponse]
)
def get_upcoming_events(
    db: Session = Depends(get_db)
):
    # Fetch only upcoming events
    events = db.query(Event).filter(
        Event.event_datetime >= datetime.now()
    ).order_by(Event.event_datetime.asc()).all()

    return events

@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str = Query(None),
    venue: str = Query(None),
    category: str = Query(None),
    event_date: date = Query(None),
    min_price: float = Query(None, ge=0),
    max_price: float = Query(None, ge=0),
    db: Session = Depends(get_db)
):
    # Start with all upcoming events
    query = db.query(Event).filter(
        Event.event_datetime >= datetime.now()
    )

    # Search by event name
    if name:
        query = query.filter(Event.name.ilike(f"%{name}%"))

    # Search by venue
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))

    # Search by category
    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    # Filter by event date
    if event_date:
        start = datetime.combine(event_date, datetime.min.time())
        end = start + timedelta(days=1)

        query = query.filter(
            Event.event_datetime >= start,
            Event.event_datetime < end
        )

    # Filter by minimum price
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    # Filter by maximum price
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.event_datetime.asc()).all()