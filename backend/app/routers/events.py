from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.models.user import User
from app.routers.auth import get_admin_user

router = APIRouter()


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    location: str = Field(min_length=1, max_length=255)
    starts_at: datetime


class EventUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    location: str = Field(min_length=1, max_length=255)
    starts_at: datetime


def event_to_dict(event: Event):
    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "location": event.location,
        "starts_at": event.starts_at,
    }


@router.get("/")
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).order_by(Event.starts_at.asc()).all()
    return {
        "events": [event_to_dict(event) for event in events]
    }


@router.get("/{event_id}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return {"event": event_to_dict(event)}


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = Event(
        title=data.title.strip(),
        description=data.description,
        location=data.location.strip(),
        starts_at=data.starts_at,
    )

    if not event.title or not event.location:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title and location cannot be empty",
        )

    db.add(event)
    db.commit()
    db.refresh(event)

    return {
        "message": "Event created successfully",
        "event": event_to_dict(event),
    }


@router.put("/{event_id}")
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    title = data.title.strip()
    location = data.location.strip()

    if not title or not location:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title and location cannot be empty",
        )

    event.title = title
    event.description = data.description
    event.location = location
    event.starts_at = data.starts_at

    db.commit()
    db.refresh(event)

    return {
        "message": "Event updated successfully",
        "event": event_to_dict(event),
    }


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    db.delete(event)
    db.commit()

    return {"message": "Event deleted successfully"}
