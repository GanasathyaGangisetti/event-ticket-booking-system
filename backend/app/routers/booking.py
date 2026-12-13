
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from jose import jwt, JWTError

from app.database import get_db
from app.models.event import Event
from app.models.booking import Booking
from app.schemas.booking import BookingCreate, BookingResponse
from app.security import SECRET_KEY, ALGORITHM


router = APIRouter(
    prefix="/api",
    tags=["Bookings"]
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


# Get the currently logged-in user ID from JWT
def get_current_user_id(token: str = Depends(oauth2_scheme)):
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

        return int(user_id)

    except (JWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


# Book tickets for an event
@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book_tickets(
    event_id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    # Find the event
    event = db.query(Event).filter(
        Event.id == event_id
    ).with_for_update().first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Check whether the event has already started
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if event.event_datetime <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book tickets for a past event"
        )

    # Check available seats
    if booking_data.tickets > event.available_seats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough seats available"
        )

    # Calculate total price
    total_price = event.ticket_price * booking_data.tickets

    # Create booking record
    new_booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=booking_data.tickets,
        total_price=total_price,
        booking_datetime=datetime.utcnow(),
        status="confirmed"
    )

    try:
        # Reduce available seats and save booking
        event.available_seats -= booking_data.tickets

        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        return new_booking

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Booking failed. Please try again."
        )


# Get all bookings of the currently logged-in user
@router.get(
    "/bookings/me",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == user_id
    ).order_by(
        Booking.booking_datetime.desc()
    ).all()

    return bookings


# Cancel an existing booking
@router.post("/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    try:
        # Find the booking
        booking = db.query(Booking).filter(
            Booking.id == booking_id
        ).with_for_update().first()

        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )

        # Check whether this booking belongs to the logged-in user
        if booking.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot cancel another user's booking"
            )

        # Check whether the booking is already cancelled
        if booking.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled"
            )

        # Find the corresponding event
        event = db.query(Event).filter(
            Event.id == booking.event_id
        ).with_for_update().first()

        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        # Get the current UTC time
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        # Prevent cancellation after the event starts
        if event.event_datetime <= now:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel booking after the event starts"
            )

        # Restore the available seats
        event.available_seats += booking.tickets

        # Update booking status
        booking.status = "cancelled"

        # Save changes
        db.commit()
        db.refresh(booking)
        db.refresh(event)

        return {
            "message": "Booking cancelled successfully",
            "booking_id": booking.id,
            "cancelled_tickets": booking.tickets,
            "available_seats": event.available_seats,
            "status": booking.status
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Cancellation failed. Please try again."
        )
