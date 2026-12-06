from sqlalchemy import Column, Integer, String, Text, DateTime

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String(255), nullable=False)
    starts_at = Column(DateTime(timezone=True), nullable=False)
