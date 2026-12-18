from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.models.registration import Registration
from app.models.user import User
from app.routers.auth import get_current_user

router = APIRouter()


class RegistrationCreate(BaseModel):
    event_id: int = Field(gt=0)


def registration_to_dict(registration: Registration):
    return {
        "id": registration.id,
        "user_id": registration.user_id,
        "event_id": registration.event_id,
        "registered_at": registration.registered_at,
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def register_for_event(
    data: RegistrationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == data.event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    existing_registration = (
        db.query(Registration)
        .filter(
            Registration.user_id == current_user.id,
            Registration.event_id == data.event_id,
        )
        .first()
    )

    if existing_registration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already registered for this event",
        )

    registration = Registration(
        user_id=current_user.id,
        event_id=data.event_id,
    )

    db.add(registration)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already registered for this event",
        )

    db.refresh(registration)

    return {
        "message": "Successfully registered for event",
        "registration": registration_to_dict(registration),
    }


@router.get("/")
def list_my_registrations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    registrations = (
        db.query(Registration)
        .filter(Registration.user_id == current_user.id)
        .order_by(Registration.registered_at.desc())
        .all()
    )

    results = []

    for registration in registrations:
        event = db.query(Event).filter(Event.id == registration.event_id).first()
        results.append({
            **registration_to_dict(registration),
            "event": {
                "id": event.id,
                "title": event.title,
                "location": event.location,
                "starts_at": event.starts_at,
            } if event else None,
        })

    return {"registrations": results}


@router.get("/{registration_id}")
def get_my_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    registration = (
        db.query(Registration)
        .filter(
            Registration.id == registration_id,
            Registration.user_id == current_user.id,
        )
        .first()
    )

    if registration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    return {"registration": registration_to_dict(registration)}


@router.delete("/{registration_id}")
def cancel_my_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    registration = (
        db.query(Registration)
        .filter(
            Registration.id == registration_id,
            Registration.user_id == current_user.id,
        )
        .first()
    )

    if registration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    db.delete(registration)
    db.commit()

    return {"message": "Registration cancelled successfully"}
