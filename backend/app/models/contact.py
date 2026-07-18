from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.core.database import Base

class ContactRequest(Base):
    __tablename__ = "contact_requests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String)
    email = Column(String, index=True)
    comment = Column(Text)

    ai_sentiment = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)