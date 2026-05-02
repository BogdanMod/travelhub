from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Booking, Tour, User
from schemas import BookingCreate, BookingResponse, BookingStatusUpdate
from routers.users import get_current_user

router = APIRouter(prefix="/bookings", tags=["bookings"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("", response_model=list[BookingResponse])
def get_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@router.post("", status_code=201, response_model=BookingResponse)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tour = db.query(Tour).filter(Tour.id == booking_data.tour_id).first()
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")

    if tour.organizer_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot book your own tour")

    existing = db.query(Booking).filter(
        Booking.tour_id == booking_data.tour_id,
        Booking.user_id == current_user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already booked")

    confirmed_count = db.query(Booking).filter(
        Booking.tour_id == booking_data.tour_id,
        Booking.status == "confirmed",
    ).count()

    if confirmed_count >= tour.max_people:
        raise HTTPException(status_code=400, detail="Tour is full")

    booking = Booking(tour_id=booking_data.tour_id, user_id=current_user.id)
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/my", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Booking).filter(Booking.user_id == current_user.id).all()


@router.get("/incoming", response_model=list[BookingResponse])
def get_incoming_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Booking).join(Tour).filter(
        Tour.organizer_id != current_user.id
    ).all()

@router.get("/{booking_id}/details")
def get_booking_details(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {
        "booking_id": booking.id,
        "status": booking.status,
        "tour": booking.tour.title,
        "user": booking.user.name,
    }
    
    
@router.patch("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: int,
    status_data: BookingStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.tour.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    allowed_statuses = {"confirmed", "cancelled"}
    if status_data.status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")

    booking.status = status_data.status
    db.commit()
    db.refresh(booking)
    return booking


@router.delete("/{booking_id}", status_code=204)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    if booking.status == "confirmed":
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel a confirmed booking",
        )

    booking.status = "cancelled"
    db.commit()
