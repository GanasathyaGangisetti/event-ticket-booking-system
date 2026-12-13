
from datetime import datetime, date, timedelta

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query
)
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
from app.security import SECRET_KEY, ALGORITHM


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


# ---------------- AUTHENTICATION ----------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )

        user = db.query(User).filter(
            User.id == int(user_id)
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        return user

    except (JWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )


# ---------------- ADMIN AUTHORIZATION ----------------

def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this operation"
        )

    return current_user


# ---------------- CREATE EVENT ----------------

@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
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


# ---------------- GET UPCOMING EVENTS ----------------

@router.get(
    "/",
    response_model=list[EventResponse]
)
def get_upcoming_events(
    db: Session = Depends(get_db)
):
    return db.query(Event).filter(
        Event.event_datetime >= datetime.now()
    ).order_by(
        Event.event_datetime.asc()
    ).all()


# ---------------- SEARCH EVENTS ----------------

@router.get(
    "/search",
    response_model=list[EventResponse]
)
def search_events(
    name: str = Query(None),
    venue: str = Query(None),
    category: str = Query(None),
    event_date: date = Query(None),
    min_price: float = Query(None, ge=0),
    max_price: float = Query(None, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Event).filter(
        Event.event_datetime >= datetime.now()
    )

    if name:
        query = query.filter(
            Event.name.ilike(f"%{name}%")
        )

    if venue:
        query = query.filter(
            Event.venue.ilike(f"%{venue}%")
        )

    if category:
        query = query.filter(
            Event.category.ilike(f"%{category}%")
        )

    if event_date:
        start = datetime.combine(
            event_date,
            datetime.min.time()
        )
        end = start + timedelta(days=1)

        query = query.filter(
            Event.event_datetime >= start,
            Event.event_datetime < end
        )

    if min_price is not None:
        query = query.filter(
            Event.ticket_price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Event.ticket_price <= max_price
        )

    return query.order_by(
        Event.event_datetime.asc()
    ).all()


# ---------------- UPDATE EVENT ----------------

@router.put(
    "/{event_id}",
    response_model=EventResponse
)
def update_event(
    event_id: int,
    event_data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    duplicate = db.query(Event).filter(
        Event.event_code == event_data.event_code,
        Event.id != event_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists"
        )

    for key, value in event_data.model_dump().items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


# ---------------- DELETE EVENT ----------------

@router.delete(
    "/{event_id}"
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    existing_booking = db.query(
        db.query(Event).filter(Event.id == event_id).exists()
    ).scalar()

    # Do not delete an event that has booking records.
    from app.models.booking import Booking

    has_bookings = db.query(Booking).filter(
        Booking.event_id == event_id
    ).first()

    if has_bookings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete an event with booking history"
        )

    db.delete(event)
    db.commit()

    return {"message": "Event deleted successfully"}


# ---------------- ADD SEATS ----------------

@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse
)
def add_seats(
    event_id: int,
    seats: int = Query(..., gt=0),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    event.available_seats += seats

    db.commit()
    db.refresh(event)

    return event
